# Vigia de grupos — ofertas relâmpago

Automação que varre canais públicos de promoções no Telegram (via t.me/s/<canal>),
filtra candidatos, verifica vendedor/preço ao vivo no Mercado Livre e sobe itens
aprovados para postagem.

## Arquivos

- `sweep.js` — extrai posts novos de um canal t.me/s (rodar no browser; MINID é substituído pelo último id visto do canal).
- `merge_sweep.sh` — junta os resultados dos 6 canais, aplica exclusões, detecta brush pen, atualiza o acervo (`rastreio_dia.tsv`) e os últimos ids (`last_ids.txt`).
- `candidates.py` — filtra quedas alegadas >= 30% e faz dedupe por produto (`seen_products.txt`).
- `parse_rastreio.py` — gera o CSV categorizado do acervo (persistência horária).
- `ex2.js` — dado um link de afiliado ML (meli.la), extrai vendedor, preços ao vivo e link limpo do produto.
- `ex3.js` — variante do ex2 que também tenta nota/avaliações (usada na checagem de falsificados).

## Fluxo (a cada ~5 min)

1. Varre lobaopromo, gatunopromos, pobres, urubupromo, ClubeKotas, promonocontext.
2. `merge_sweep.sh` -> `candidates.py`.
3. Cada candidato: verifica vendedor + preço ao vivo com `ex2.js` e, se falsificável, comentários do anúncio.
4. Classifica: AUTO-POST (vai pro post) / REJEITADO / silêncio (crônico, repetido, roupa-ML, genérico, abaixo do filtro). Sem "olho humano": suspeita sem validação possível = REJEITADO (regra 7).

## Regras vigentes

Ver `REGRAS.md`.
