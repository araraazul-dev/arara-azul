# Bot Panvel - tabela diaria de precos cheios

Gera todo dia, num horario aleatorio entre 4h e 5h (America/Sao_Paulo),
a tabela de produtos da Panvel com tres colunas:

| produto | marca | preco |

- **Sempre preco cheio** (`originalPrice`, o "de"; nunca promocao).
- **So o que e vendido e entregue pela propria Panvel**: a Panvel virou
  marketplace e o filtro `sellers=Panvel` da propria busca dela exclui
  os vendedores terceiros.
- **Sem remedios** (regra dela, 06/12): o criterio e o campo
  `event.itemCategory1` que o proprio site poe em cada item. Sai tudo
  que e `Medicamentos` (genericos, referencia, controlados, especiais)
  e `Panvel Clinic` (vacinas e aplicacoes, que sao servicos, nao
  produtos). Grupos de categoria mistos (ex.: vitaminas) sao varridos
  inteiros e o corte acontece item a item, nao por grupo.
- Assim que gera, envia o CSV + resumo no grupo **adm promos**
  (chat_id `-5387656596`), sempre pelo bot **@curadoriapromosonsabot**.
  O especialista em farmacia le a tabela do grupo as 5h.

## Como roda (autonomo, gratis, GitHub Actions)

O workflow `.github/workflows/panvel.yml` dispara todo dia 07:00 UTC
(4h em Sao Paulo). O passo "Sorteia o minuto" dorme um tempo aleatorio
de 0 a 55 minutos, entao a tabela sai num horario randomico entre 4h00
e 4h55 BRT, sem ninguem agendar nada. Ao final commita
`bots/panvel/data/` (JSON pra outros bots, CSV pro grupo).

Rodar na mao: aba Actions > "Tabela Panvel diaria" > Run workflow
(o input `enviar=false` gera e commita sem postar no grupo).

## Metodo de acesso (a parte dificil)

panvel.com fica atras de **Akamai**. O bloqueio e por impressao digital
de TLS, nao por IP: curl e python puros levam 403 de qualquer
datacenter (testado), mas a biblioteca **curl_cffi** imitando o TLS do
Chrome recebe 200 direto do runner do GitHub. Sem proxy, sem custo.

1. `coletor.py` abre sessao curl_cffi (impersonate chrome), pega os
   cookies da home e chama a API interna do front:
   `POST /api/v3/search?type=CSR&uf=RS` com os headers que o front manda
   (`user-id`, `client-ip`, `sessionId`, `search-new` — sem eles a API
   devolve 400). Busca vazia filtrada por `sellers=Panvel`, varrendo
   grupo a grupo (`descricao_da_categoria_2`) porque a busca geral trava
   em 10.000 resultados. Paginas de 100, 0,3s entre elas.
2. `monta_tabela.py` deduplica por `panvelCode`, corta medicamentos,
   grava `data/tabela_panvel.json` e `data/tabela_panvel.csv` e envia
   pro grupo. Antes de postar ele confere via getMe que o bot e o
   @curadoriapromosonsabot e via getChat que o grupo e o adm promos;
   qualquer divergencia aborta sem postar.

Cobertura medida em 06/12/2026: 22.137 itens brutos, 10.605 produtos
unicos vendidos pela Panvel depois do corte de medicamentos, 69 grupos
de categoria, ~6 minutos de coleta.

## Variaveis (secrets do repo)

- `PANVEL_BOT_TOKEN` (ou cai no `TELEGRAM_BOT_TOKEN`): token do
  @curadoriapromosonsabot.
- `PANVEL_CHAT_ID` (ou cai no `TELEGRAM_CHAT_ID`): `-5387656596`.
- `PANVEL_ENVIAR`: `0` gera sem postar (o workflow ja cuida disso).

## Historico

A primeira versao (`coletor.js`) rodava dentro de um navegador real
dirigido por agente, porque a hipotese era bloqueio por IP. O teste com
curl_cffi derrubou essa hipotese e o bot virou 100% Actions.
