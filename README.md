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

## Conector Apify completo

Na aba **Conexões MCP**: cole o token Apify (Console → Settings → API & Integrations), salve localmente, clique **Testar conexão** (`GET /v2/users/me`), busque Actors na Store (`GET /v2/store`), execute um Actor com input JSON (`POST /v2/acts/{id}/runs`), acompanhe o run (`GET /v2/actor-runs/{id}`), aborte se precisar, leia o dataset (`GET /v2/datasets/{id}/items`) e importe os resultados como ofertas para validar. Erros da API aparecem na tela com status e mensagem. O token fica só no navegador do usuário, mascarado, nunca neste repositório.

## Mapa do funil, IA via MCP e open source

- **Mapa do Funil**: informe o domínio e o painel testa 20 caminhos prováveis (página, VSL, quiz, checkout, order bump, upsell, downsell, obrigado, membros, WhatsApp, bio), classifica a etapa, abre cada link para conferência e salva o mapa na oferta escolhida. Caminho não confirmado fica [PROVA PENDENTE]. Botão Apify prepara o Actor `apify~web-scraper` para rastrear o domínio.
- **IA + Open Source**: busca ao vivo de repositórios no GitHub (MCP, agentes, scraping, Ads Library, automação, LLM local) com estrelas, linguagem e licença; adicionar repo à configuração MCP, copiar `.mcp.json`, copiar `git clone` e gerar prompt de análise da oferta para o Claude Code usando Apify + Lovable MCP.
- Design registrado em `DESIGN.md`: identidade radar grafite/âmbar, sem cara genérica de IA.
