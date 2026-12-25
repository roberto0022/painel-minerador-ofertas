# Instalação do backend seguro

O frontend não recebe mais o token da Apify. Todas as chamadas passam por este serviço FastAPI, e a credencial fica no servidor em `APIFY_TOKEN`.

## Requisitos

- VPS Ubuntu com Docker e Docker Compose.
- Um domínio/subdomínio apontado para a VPS, por exemplo `api.seudominio.com`.
- Token Apify criado no painel oficial.

## 1. Preparar o servidor

Na raiz do repositório:

```bash
cp .env.example .env
nano .env
```

Preencha:
- `APIFY_TOKEN`: token secreto da Apify.
- `PANEL_API_KEY`: gere uma chave de acesso longa e aleatória com `openssl rand -hex 32`. Essa chave protege o endpoint do backend contra uso público não autorizado.
- `CORS_ORIGINS`: origem exata do painel publicado, por exemplo `https://oferta-funnel-radar.lovable.app`.
- Mantenha os demais valores padrão inicialmente.

Nunca publique, envie ao Git ou compartilhe o arquivo `.env`.

## 2. Subir o serviço

```bash
docker compose up -d --build
docker compose ps
curl http://127.0.0.1:8000/api/health
```

A resposta esperada contém `"ok": true` e `"apify_configured": true`. Não retorna o token.

O container escuta somente em `127.0.0.1:8000`; exponha-o à internet por um proxy reverso com HTTPS, não abrindo a porta 8000 publicamente. O banco SQLite fica no volume Docker `minerador-data`, preservado entre reinicializações do container.

## 3. Proxy reverso Nginx

Exemplo para o bloco HTTPS do subdomínio da API (configure os certificados TLS no servidor):

```nginx
server {
    listen 443 ssl http2;
    server_name api.seudominio.com;

    # Configure ssl_certificate e ssl_certificate_key para seus certificados.

    location /api/ {
        proxy_pass http://127.0.0.1:8000/api/;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_connect_timeout 10s;
        proxy_read_timeout 60s;
    }

    location / {
        return 404;
    }
}
```

Depois de habilitar o site e validar a configuração, recarregue o Nginx.

## 4. Conectar o painel

1. Abra a aba **Conexões MCP**.
2. Em **Backend seguro + Apify**, informe `https://api.seudominio.com`.
3. Cole no campo **Chave de acesso do painel** o mesmo valor configurado em `PANEL_API_KEY` no `.env` do servidor. Essa chave é diferente do token Apify e não fica salva no navegador.
4. Clique em **Salvar endereço do backend**.
5. Clique em **Testar backend e conexão Apify**.
6. Use **Baixar ofertas do servidor** para carregar a base central ou **Enviar ofertas para o servidor** para gravar a base local. As alterações posteriores são sincronizadas automaticamente enquanto o endereço e a chave estiverem preenchidos.
7. Só comece a minerar quando o painel indicar que backend e Apify estão conectados.

Se o frontend e o backend estiverem no mesmo domínio, deixe a URL vazia e configure o proxy reverso para encaminhar `/api/` ao serviço.

## 5. Testes

```bash
cd backend
python -m pip install -r requirements.txt
pytest -q
cd ..
python scripts/check_frontend.py
```

Os testes verificam a lista de endpoints permitidos, rejeitam caminhos arbitrários, exigem a chave do painel e testam gravação/leitura do SQLite e do estado de monitoramento. A verificação do frontend usa Node para validar a sintaxe JavaScript e impedir atributos de eventos inline. Faça também um teste real de conexão pelo painel após publicar o serviço.

## Segurança e limitações

- O token nunca deve ser colocado em campos do navegador ou no código-fonte.
- O backend exige `PANEL_API_KEY`, aceita somente rotas Apify pré-definidas e limita requisições por IP.
- Configure CORS com a origem exata do painel.
- Use HTTPS e mantenha o sistema operacional, Docker e dependências atualizados.
- O limitador atual é em memória por processo; se executar múltiplas réplicas, use um limitador compartilhado (por exemplo Redis).
- A autenticação do usuário do painel e o armazenamento centralizado das ofertas ainda precisam ser adicionados antes de oferecer o sistema como SaaS multiusuário. O backend atual protege a credencial Apify, mas não implementa contas de usuário.
