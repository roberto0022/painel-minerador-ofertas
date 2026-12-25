import pytest
from fastapi.testclient import TestClient
import app as app_module
from app import validate_apify_path


@pytest.mark.parametrize("path,method", [
    ("/users/me", "GET"),
    ("/store?search=facebook&limit=10", "GET"),
    ("/acts/apify~playwright-scraper/runs", "POST"),
    ("/actor-runs/abc_123", "GET"),
    ("/actor-runs/abc_123/abort", "POST"),
    ("/datasets/abc_123/items?clean=true&limit=100", "GET"),
])
def test_allowed_routes(path, method):
    assert validate_apify_path(path, method) == path


@pytest.mark.parametrize("path,method", [
    ("https://evil.example", "GET"),
    ("//evil.example/path", "GET"),
    ("/../../etc/passwd", "GET"),
    ("/users/me", "POST"),
    ("/datasets/abc/items", "POST"),
    ("/anything/arbitrary", "GET"),
])
def test_rejects_unsafe_routes(path, method):
    with pytest.raises(ValueError):
        validate_apify_path(path, method)
\n\ndef test_proxy_rejects_missing_or_wrong_panel_key(monkeypatch):
    monkeypatch.setattr(app_module, "PANEL_API_KEY", "unit-test-secret")
    monkeypatch.setattr(app_module, "APIFY_TOKEN", "unit-test-apify-token")
    client = TestClient(app_module.app)

    missing = client.post("/api/apify/proxy", json={"path": "/users/me"})
    wrong = client.post(
        "/api/apify/proxy",
        headers={"X-Panel-Key": "wrong"},
        json={"path": "/users/me"},
    )
    assert missing.status_code == 401
    assert wrong.status_code == 401

def test_offers_database_round_trip(tmp_path, monkeypatch):
    monkeypatch.setattr(app_module, "PANEL_API_KEY", "unit-test-secret")
    monkeypatch.setattr(app_module, "DATABASE_PATH", str(tmp_path / "offers.sqlite"))
    client = TestClient(app_module.app)
    headers = {"X-Panel-Key": "unit-test-secret"}
    sample = [{"id": "one", "nome": "Oferta teste", "nota": 7}]

    saved = client.put("/api/offers", headers=headers, json={"offers": sample})
    loaded = client.get("/api/offers", headers=headers)

    assert saved.status_code == 200
    assert saved.json()["count"] == 1
    assert loaded.status_code == 200
    assert loaded.json()["offers"] == sample

def test_monitoring_state_round_trip_and_allowlist(tmp_path, monkeypatch):
    monkeypatch.setattr(app_module, "PANEL_API_KEY", "unit-test-secret")
    monkeypatch.setattr(app_module, "DATABASE_PATH", str(tmp_path / "state.sqlite"))
    client = TestClient(app_module.app)
    headers = {"X-Panel-Key": "unit-test-secret"}
    state = {
        "mineradorWatchlist": ["example.com"],
        "mineradorHistorico": {"example.com": {"snaps": []}},
    }

    saved = client.put("/api/state", headers=headers, json={"state": state})
    loaded = client.get("/api/state", headers=headers)
    rejected = client.put("/api/state", headers=headers, json={"state": {"admin": True}})

    assert saved.status_code == 200
    assert loaded.status_code == 200
    assert loaded.json()["state"] == state
    assert rejected.status_code == 400
