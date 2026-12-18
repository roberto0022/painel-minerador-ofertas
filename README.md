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
