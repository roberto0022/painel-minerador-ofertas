# Testes do painel

- Sintaxe JS validada com `node --check` no script extraído do `index.html`.
- JSON da base e `.mcp.json` validados com `python3 -m json.tool`.
- Apify sem token responde 401 pedindo autenticação (esperado); MCP Apify idem.
- GitHub Search API responde com repositórios reais.
- GitHub Pages servindo HTTP 200 com a versão atual.
- Alertas gráficos: toast vermelho para erro, verde para sucesso, captura global de `error` e `unhandledrejection`.
- Gráfico ao vivo redesenha a cada filtro (top 10 por oportunidade).
