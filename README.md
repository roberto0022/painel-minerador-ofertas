# Painel Minerador de Ofertas

Painel de validação de ofertas mineradas: 18 ofertas, filtros avançados de validação, presets, selo calculado, pontuação de oportunidade, detalhe com funil/criativo/mapa de atenção inferido, comparar, adicionar/editar/excluir com persistência local, exportar/importar JSON e aba de conexões MCP.

Publicado no Lovable: https://oferta-funnel-radar.lovable.app
Projeto Lovable: https://lovable.dev/projects/29de2ae3-410b-4a72-a39d-f4abc76d0e51

## Rodar local

```bash
python3 -m http.server 8000
```

Abra http://localhost:8000

## Conexões MCP

Apify no Claude Code:

```bash
claude mcp add apify "https://mcp.apify.com" -t http
```

Lovable no Claude Code:

```bash
claude mcp add lovable "https://mcp.lovable.dev" -t http
```

No Lovable, o conector Apify entra em Connectors → Add custom → MCP server, URL `https://mcp.apify.com`, autenticação OAuth. Nenhum token fica neste repositório.

## Regra de prova

Anúncio ativo é sinal de investimento, não prova de lucro. O que não foi visto fica [PROVA PENDENTE]. Mapa de atenção é inferência, não heatmap real.

## Conector Apify com backend seguro

O painel não solicita nem guarda o token Apify no navegador. As chamadas passam pelo backend FastAPI, que lê `APIFY_TOKEN` de uma variável de ambiente no servidor e permite somente os endpoints necessários da Apify. A aba **Conexões MCP** recebe a URL pública do backend e a chave `PANEL_API_KEY` (diferente do token Apify), e testa a saúde do serviço e a autenticação Apify. O frontend não contém manipuladores JavaScript inline; ações dinâmicas usam delegação de eventos.

Para instalar no VPS, siga **[DEPLOY_BACKEND.md](DEPLOY_BACKEND.md)**. Há Dockerfile, Docker Compose, exemplo de variáveis em `.env.example`, proxy Nginx, persistência SQLite para ofertas, histórico, watchlist e alertas, além de testes automatizados em `backend/`. A aba Conexões MCP permite baixar/enviar os dados centrais; alterações são sincronizadas automaticamente enquanto a conexão está autenticada. Nunca comite o arquivo `.env`.

## Mapa do funil, IA via MCP e open source

- **Mapa do Funil**: informe o domínio e o painel testa 20 caminhos prováveis (página, VSL, quiz, checkout, order bump, upsell, downsell, obrigado, membros, WhatsApp, bio), classifica a etapa, abre cada link para conferência e salva o mapa na oferta escolhida. Caminho não confirmado fica [PROVA PENDENTE]. Botão Apify prepara o Actor `apify~web-scraper` para rastrear o domínio.
- **IA + Open Source**: busca ao vivo de repositórios no GitHub (MCP, agentes, scraping, Ads Library, automação, LLM local) com estrelas, linguagem e licença; adicionar repo à configuração MCP, copiar `.mcp.json`, copiar `git clone` e gerar prompt de análise da oferta para o Claude Code usando Apify + Lovable MCP.
- Design registrado em `DESIGN.md`: identidade radar grafite/âmbar, sem cara genérica de IA.
