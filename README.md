# Radar de promos

Programa da Maite, roda sozinho no GitHub dela, de graca, sem depender de
ninguem. A cada 5 minutos ele le os canais de promo do Telegram, separa o
que e novo, faz a verificacao mecanica (regras no MANUAL.md) e posta no
grupo privado dela com o veredito. Ela escolhe o que vai pro ar.

## Passo a passo do zero

### 1. Criar a conta no GitHub (pula se ja tiver)

1. Abre https://github.com/signup
2. Coloca teu e-mail, cria uma senha, escolhe um nome de usuario.
3. Confirma o e-mail que o GitHub manda.

### 2. Criar o repositorio

1. Logada, abre https://github.com/new
2. Em "Repository name" bota um nome neutro, por exemplo `arara-azul`.
3. Deixa marcado **Public** (importante: no publico o GitHub Actions e
   gratis sem limite pratico; no privado o plano gratis nao aguenta rodar
   de 5 em 5 minutos o mes inteiro).
4. Marca "Add a README file" NAO precisa. Clica em **Create repository**.

### 3. Subir os arquivos

1. Na pagina do repo, clica em **Add file** > **Upload files**.
2. Arrasta TODOS os arquivos e pastas deste pacote, mantendo a estrutura:

   ```
   src/curadoria.py
   src/lembretes.py
   config.json
   MANUAL.md
   README.md
   data/seen.json
   data/posted.json
   data/lembretes.json
   .github/workflows/curadoria.yml
   ```

   Dica: o Windows/Linux esconde a pasta `.github` porque ela comeca com
   ponto. Na janela de upload, arrasta a pasta inteira do pacote que vai
   tudo junto. Se a `.github` nao for, cria na mao: **Add file** >
   **Create new file** e no nome digita
   `.github/workflows/curadoria.yml` e cola o conteudo do arquivo.
3. Clica em **Commit changes**.

### 4. Criar o bot e o grupo no Telegram (pula o que ja tiver feito)

1. No Telegram, fala com o **@BotFather**.
2. Manda `/newbot`, escolhe um nome e um usuario pro bot. Ele devolve um
   **token** (um texto tipo `123456:ABC-DEF...`). Guarda com carinho e
   nao posta ele em nenhum chat.
3. Cria o **grupo privado** no Telegram e adiciona o bot como admin.
4. Manda qualquer mensagem no grupo (pro bot enxergar o grupo).

### 5. Descobrir o chat_id do grupo

1. No navegador, abre (trocando TOKEN pelo token do bot):

   `https://api.telegram.org/botTOKEN/getUpdates`

2. Procura no texto por `"chat":{"id":` seguido de um numero negativo
   grande, tipo `-1001234567890`. Esse numero e o chat_id.

### 6. Guardar os segredos no repo

1. Na pagina do repo: **Settings** > **Secrets and variables** >
   **Actions** > **New repository secret**.
2. Cria dois:
   - Name: `TELEGRAM_BOT_TOKEN` | Secret: o token do bot
   - Name: `TELEGRAM_CHAT_ID` | Secret: o chat_id (com o sinal de menos)

Os segredos nunca aparecem no codigo nem nos logs. Repo publico nao expoe
segredo.

### 7. Ligar e testar

1. Na pagina do repo, aba **Actions**. Se o GitHub pedir, clica em
   **I understand my workflows, go ahead and enable them**.
2. Clica no workflow **Radar de promos** > **Run workflow** >
   **Run workflow** de novo.
3. Espera 1 minuto e clica na rodada pra ver o log. Na primeira vez ele
   so marca os posts antigos como vistos (nao posta nada, pra nao floodar
   o grupo). Da segunda em diante, so entra promo nova.
4. Quando aparecer promo nova nos canais, ela cai no grupo com o veredito:
   PASSA, DUVIOSO (balanca) ou NAO PASSA.

Depois disso ele roda sozinho de 5 em 5 minutos, de graca.

## Limites honestos

- O agendador do GitHub pode atrasar alguns minutos em horario de pico.
  Na pratica a varredura sai entre 5 e 15 minutos. Pra cacar promo relampago
  isso costuma bastar.
- O programa le as paginas publicas dos canais (t.me/s). Se o Telegram
  mudar essas paginas, o programa pode precisar de ajuste.
- A verificacao e mecanica: ela pega o obvio e marca o estranho com a
  balanca. A palavra final e sempre tua.

## Ajustes

Tudo que e numero ou lista fica no `config.json`:

- `channels`: canais lidos
- `anchor_domains`, `marketplace_domains`, `known_store_domains`: base de
  lojas
- `min_discount_pct`: 0 = sem minimo, queda real basta (regra atual)
- `max_posts_per_run`: teto de postagens por rodada

As regras em texto ficam no `MANUAL.md`. Mudou a regra, muda os dois.

## Lembretes 3x ao dia

Alem da curadoria, o programa manda um lembrete no grupo 3 vezes ao dia,
em minuto ALEATORIO dentro de cada janela (horario de Sao Paulo):

- 5h-6h
- 11h-12h
- 17h-18h

O lembrete avisa que e hora de olhar os grupos de WhatsApp e listar as
promocoes que estao rolando por la. So isso, essa e a unica funcao.

Como funciona por dentro: na primeira rodada do dia o programa sorteia um
minuto dentro de cada janela e grava em `data/lembretes.json`. Nas rodadas
seguintes, quando o minuto sorteado chega, o lembrete vai pro grupo. Se o
GitHub atrasar, o lembrete sai na primeira rodada depois do minuto
(atraso, nunca perda).

Pra ajustar, tudo fica na chave `lembretes` do `config.json`:

- `mensagem`: o texto do lembrete
- `janelas`: os horarios
- `ativado`: false desliga sem apagar nada

Mesmo bot ou segundo bot? Por padrao os lembretes saem pelo MESMO bot das
promos. Se um dia quiser um segundo bot so pros lembretes, e so criar dois
secrets novos (`LEMBRETES_BOT_TOKEN` e `LEMBRETES_CHAT_ID`, secao 6) que
eles passam na frente. Nao precisa mexer no codigo.

## Validação do banco de imagens (Maitê)
src/validar_banco.py: envia no @onsinhabot cada foto pendente com botões Aprovar/Reprovar; o toque grava no banco. `processar` precisa ser o único consumidor de callback_query do bot (poll.py de outro bot/offset não deve engolir). Fotos de antes de hoje: `banco_imagens.importar_anteriores` (entram aprovadas, menos creme roxo Elseve, que fica pendente).
