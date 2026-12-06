# bot sephora

Tabela diaria do catalogo completo da Sephora Brasil: produto | marca | preco cheio (nunca promocional). Sem taxonomia, independente dos outros bots.

- Metodo: site Salesforce Commerce Cloud, HTTP simples. Categorias e marcas pelo sitemap_1-category.xml, paginacao ?start=N&sz=15, cards com marca, nome e preco (product-standard-price quando em oferta). Dedupe por id. Cobertura comparada com sitemap_0-product.xml.
- Saida: data/tabela_sephora.json (lida pelo revisor) e data/tabela_sephora.txt (enviado ao adm promos como documento).
- Envio: @curadoriapromosonsabot, token em TELEGRAM_BOT_TOKEN (secret CURADORIA_BOT_TOKEN). Erro (excecao ou menos de 4000 produtos) vira mensagem curta no adm.
- Horario: workflow_bot_sephora.yml (copia em .github/workflows) roda 06:50 UTC + sleep aleatorio 0-25 min, saida entre ~4h e 5h BRT.
- Teste local: python3 bots/sephora/bot_sephora.py --segundos 100 [--sem-envio] [--forcar-erro]
