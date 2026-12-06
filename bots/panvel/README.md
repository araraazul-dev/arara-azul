# Bot Panvel - tabela diaria de precos cheios

Gera todo dia, num horario aleatorio entre 4h e 5h (America/Sao_Paulo),
a tabela de produtos da Panvel com tres colunas:

| produto | marca | preco |

- **Sempre preco cheio** (`originalPrice`, o "de"; nunca promocao).
- **Sem remedios** (regra dela, 06/12): o criterio e o campo
  `event.itemCategory1` que o proprio site poe em cada item. Sai tudo
  que e `Medicamentos` (genericos, referencia, controlados, especiais)
  e `Panvel Clinic` (vacinas e aplicacoes, que sao servicos, nao
  produtos). Grupos de categoria mistos (ex.: vitaminas) sao varridos
  inteiros e o corte acontece item a item, nao por grupo.
- **So o que e vendido e entregue pela propria Panvel**: a Panvel virou
  marketplace e o filtro `sellers=Panvel` da propria busca dela exclui
  os vendedores terceiros.
- Assim que gera, envia o CSV + resumo no grupo **adm promos**
  (chat_id `-5387656596`).

## Metodo de acesso (a parte dificil)

panvel.com fica atras de **Akamai**: qualquer requisicao de datacenter
(curl, python, runner do GitHub Actions) leva 403, mesmo com headers de
navegador. O que funciona e um **navegador Chrome de verdade** com os
cookies/sessao do site: dentro dele, a API interna do front responde.

1. Abrir uma aba em `https://www.panvel.com/` (qualquer pagina serve,
   e so pra ter a origem e a sessao).
2. Executar `coletor.js` nessa aba. Ele chama a API interna do front:
   `POST /api/v3/search?type=CSR&uf=RS` com os headers que o front manda
   (`user-id`, `client-ip`, `sessionId`, `search-new`), busca vazia
   filtrada por `sellers=Panvel`, varrendo grupo a grupo
   (`descricao_da_categoria_2`) porque a busca geral trava em 10.000
   resultados. Paginas de 100 itens.
3. Juntar os lotes com `monta_tabela.py`, que deduplica por
   `panvelCode`, grava `data/tabela_panvel.json` e
   `data/tabela_panvel.csv` e envia pro grupo.

Cobertura medida em 06/12/2026: ~10 mil produtos unicos vendidos pela
Panvel, 69 grupos de categoria, ~6 minutos de coleta.

## Agendamento do horario aleatorio

Um unico wake diario na Instinct. A cada rodada o programa sorteia um
novo minuto entre 4h00 e 4h59 (America/Sao_Paulo) e **atualiza o mesmo
wake** (nunca cria um segundo). Assim o horario muda todo dia sem
acumular agendamentos.

## Variaveis

- `PANVEL_BOT_TOKEN`: token do bot do Telegram que posta no grupo.
- `PANVEL_CHAT_ID`: chat do grupo adm promos (`-5387656596`).
