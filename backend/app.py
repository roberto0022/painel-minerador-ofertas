import os
import re
import secrets
import time
from collections import defaultdict, deque
from typing import Any

import httpx
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

APIFY_BASE = "https://api.apify.com/v2"
APIFY_TOKEN = os.getenv("APIFY_TOKEN", "").strip()
PANEL_API_KEY = os.getenv("PANEL_API_KEY", "").strip()
ALLOWED_ORIGINS = [x.strip() for x in os.getenv("CORS_ORIGINS", "").split(",") if x.strip()]
TIMEOUT = float(os.getenv("APIFY_TIMEOUT_SECONDS", "45"))
RATE_LIMIT = int(os.getenv("API_RATE_LIMIT_PER_MINUTE", "60"))

app = FastAPI(title="Painel Minerador API", version="1.0.0")
if ALLOWED_ORIGINS:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=ALLOWED_ORIGINS,
        allow_credentials=False,
        allow_methods=["GET", "POST"],
        allow_headers=["Content-Type", "X-Panel-Key"],
    )

_windows: dict[str, deque[float]] = defaultdict(deque)

# Endpoints estritamente permitidos; o painel não pode transformar este serviço
# em um proxy HTTP arbitrário.
_ALLOWED = [
    (re.compile(r"^/users/me$"), {"GET"}),
    (re.compile(r"^/store(?:\?.*)?$"), {"GET"}),
    (re.compile(r"^/acts/[A-Za-z0-9~._-]+/runs$"), {"POST"}),
    (re.compile(r"^/actor-runs/[A-Za-z0-9_-]+$"), {"GET"}),
    (re.compile(r"^/actor-runs/[A-Za-z0-9_-]+/abort$"), {"POST"}),
    (re.compile(r"^/datasets/[A-Za-z0-9_-]+/items(?:\?.*)?$"), {"GET"}),
]


def validate_apify_path(path: str, method: str) -> str:
    if not path or not path.startswith("/") or path.startswith("//") or "\\" in path or ".." in path:
        raise ValueError("Caminho Apify inválido.")
    clean = path.split("#", 1)[0]
    for pattern, methods in _ALLOWED:
        if pattern.fullmatch(clean) and method in methods:
            return clean
    raise ValueError("Endpoint ou método Apify não permitido.")


def enforce_rate_limit(key: str) -> None:
    now = time.monotonic()
    bucket = _windows[key]
    while bucket and now - bucket[0] > 60:
        bucket.popleft()
    if len(bucket) >= RATE_LIMIT:
        raise HTTPException(status_code=429, detail="Limite temporário de requisições atingido.")
    bucket.append(now)


class ProxyRequest(BaseModel):
    path: str = Field(min_length=2, max_length=500)
    method: str = Field(default="GET", pattern="^(GET|POST)$")
    body: dict[str, Any] | list[Any] | None = None


@app.get("/api/health")
async def health():
    return {"ok": True, "apify_configured": bool(APIFY_TOKEN), "panel_key_configured": bool(PANEL_API_KEY)}


@app.post("/api/apify/proxy")
async def apify_proxy(payload: ProxyRequest, request: Request):
    client_ip = request.headers.get("x-real-ip") or (request.client.host if request.client else "unknown")
    enforce_rate_limit(client_ip)
    if not PANEL_API_KEY:
        raise HTTPException(status_code=503, detail="PANEL_API_KEY não configurada no servidor.")
    supplied_key = request.headers.get("x-panel-key", "")
    if not secrets.compare_digest(supplied_key, PANEL_API_KEY):
        raise HTTPException(status_code=401, detail="Chave de acesso do painel inválida ou ausente.")
    if not APIFY_TOKEN:
        raise HTTPException(status_code=503, detail="APIFY_TOKEN não configurado no servidor.")
    try:
        path = validate_apify_path(payload.path, payload.method)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    try:
        async with httpx.AsyncClient(timeout=TIMEOUT, follow_redirects=False) as client:
            response = await client.request(
                payload.method,
                APIFY_BASE + path,
                headers={"Authorization": f"Bearer {APIFY_TOKEN}", "Accept": "application/json"},
                json=payload.body if payload.method == "POST" else None,
            )
    except httpx.TimeoutException as exc:
        raise HTTPException(status_code=504, detail="Tempo limite da Apify excedido.") from exc
    except httpx.HTTPError as exc:
        raise HTTPException(status_code=502, detail="Falha de comunicação com a Apify.") from exc

    try:
        data = response.json()
    except ValueError:
        data = {"message": response.text[:2000]}
    if response.status_code >= 400:
        detail = data.get("error", {}).get("message") if isinstance(data, dict) else None
        raise HTTPException(status_code=response.status_code, detail=detail or "A Apify recusou a solicitação.")
    return data
