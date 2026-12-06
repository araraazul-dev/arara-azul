# Spec dos bots (arara-azul)

## Tabelas diarias
- Bot 1 ZAFFARI (bots/zaffari/bot_zaffari.py): catalogo COMPLETO do Zaffari, produto | marca | preco cheio. Independente: NAO le data/taxonomia.json nem data/produtos.json. Envia a tabela no grupo adm (-5387656596) todo dia em horario RANDOMICO entre 4h e 5h BRT (um wake so).
- Bot 2 PANVEL (outro agente): idem Panvel, mesma janela 4h-5h BRT. A tabela DEVE estar publicada no adm ANTES das 5h.

## Especialistas (comparadores)
- Bot 3 ESPECIALISTA EM MERCADO: e quem tem acesso a data/taxonomia.json. Todo dia as 5h BRT le a tabela Zaffari DO PROPRIO GRUPO adm (nao le arquivo do bot 1) e compara com ML/Amazon/Magalu/Shopee. Esquema de matching (produto/marca/gramatura) aprovado por ela ANTES de codar.
- Bot 4: idem com a tabela Panvel, lida do grupo adm as 5h BRT.

## Fluxo de promos (grupo "promocoes da onsinha")
- Varredura dos canais, verificacao, link de afiliado dela, foto recortada sobre fundo de onca, legenda no padrao definitivo (MANUAL §7), reacoes do revisor (MANUAL §7.1).

## Erros e tabela anterior (regras dela 67404861, 67405795)
- Todo bot, em qualquer erro (bloqueio, 429, poucos produtos, falha do run), POSTA no grupo adm promos pelo @curadoriapromosonsabot (tabelas e avisos); posts e reacoes pelo @onsinhabot uma mensagem curta: qual bot, qual erro, horario. Nada de falha silenciosa (no workflow: passo `if: failure()`).
- Bots 3 e 4 pegam a ULTIMA tabela enviada no grupo adm para cada loja (a mais recente). Se a tabela do dia falhou (erro postado), usam a anterior e indicam a data dela no resultado.
- Execucao 100% gratuita (GitHub Actions / Render free). Sem proxy ou API paga.
