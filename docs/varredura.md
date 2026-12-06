# Varredura de promos (procedimento completo e exato)

Dona: Maitê (Telegram, pt-BR). Pode rodar sem depender de outro agente. Sem perguntas a ela. Decisão sempre **AUTO-POST** ou **REJEITADO**. Regras dela valem como estão aqui. Repo: https://github.com/araraazul-dev/arara-azul

## 0. Cadência e papel
- Rodar a cada 5 min (wake do agente de varredura). Cada ciclo: ler canais, filtrar novos, avaliar, postar o que passa, registrar. Nunca "segurar" um ciclo por estar ocupado com outra coisa: se não deu tempo de processar tudo, processar primeiro os maiores descontos e continuar no ciclo seguinte.
- Reportar ao agente pai só falhas ou novidade relevante.

## 1. Arquivos e ferramentas (no repo)
- `onsinha/scripts/tg.py` (postar/editar/apagar via @onsinhabot; token no vault `onsinhabot-36aeba`, arquivo password), `lint.py` (valida a legenda), `cut2.py` (recorte da foto), `brandrule.py`, `shopee_link.py` (link Shopee), `amz.py`.
- `onsinha/assets/onca_bg.png` (fundo da onça) e `onca_ok.txt` (lista de sha1 de fotos já aprovadas).
- Copiar para a pasta de trabalho do agente (ex.: `/downloads/state/`): tg.py, lint.py, cut2.py, brandrule.py, onca_bg.png; os scripts esperam esses caminhos (`/downloads/state/onca_bg.png`, `/downloads/state/onca_ok.txt`, `/downloads/state/v2/`).
- `src/dedupe_oferta.py`, `src/cronico.py` (referência de preço), `data/posted.json` (histórico de posts), `data/config_regras.json`.
- Estado local: `/tmp/tg_seen_all.txt` (ids de posts de canal já vistos, formato canal/id), `/downloads/state/v2/titulos_hoje_YYYYMMDD.csv` (title,id dos posts do dia), `/downloads/state/onca_ok.txt`.

## 2. Leitura dos canais
Canais públicos (6): urubupromo, gatunopromos, ClubeKotas, lobaopromo, pobres, promonocontext. Ler `https://t.me/s/<canal>` (HTML público, 200 sem login; também dá por curl) e extrair cada `.tgme_widget_message` (data-post, datetime, texto, links, foto). Só posts novos (id maior que o último visto em `/tmp/tg_seen_all.txt`). Um mesmo item aparece em vários canais: juntar pelo produto.
Descartar: post sem link de loja, roupa do ML (roupa só da Shein), cupom puro sem produto, fora do perfil.

## 3. Dedupe (regra 67512673)
Duplicado = mesma OFERTA (produto/modelo + preço + cupom), sem prazo fixo. Usar `src/dedupe_oferta.py::eh_duplicado(chave, preco, cond, historico)` com histórico de `data/posted.json` e dos `titulos_hoje_*.csv`. Repostar só se o preço cair ≥1% abaixo do menor já postado ou houver cupom/condição nova. Duplicata entre tópicos: decide `data/duplicatas_decisao.json` (animal = Pets, pessoa = tópico da pessoa).

## 4. Verificação
- Mercado Livre: abrir o produto no navegador em nuvem **config-c** (sessão logada da Maitê, `--save-cookies`; config-b e config-h são bloqueados). Conferir: vendedor oficial ou MercadoLíder + avaliações, preço ao vivo abaixo do "de". Falsificável de terceiro: ver comentários. Divergência de preço entre post e página não segura o post (posta com o preço do canal e registra a causa).
- Referência de desconto (regra 67442137 / 67853442): o "de" é a MAIS ALTA referência confiável entre: "de" do post, "antes" do anúncio, preço cheio das tabelas Zaffari/Panvel/Sephora e histórico já postado (`src/cronico.py`). Sem nenhuma referência: não postar e registrar o motivo ("reprovado: produto, motivo").
- Acesso ao ML só o necessário (sem varredura em massa). Liberar leases e registrar `tools cloud_browser report --outcome` por site.

## 5. Link de afiliada (obrigatório; sem link dela não posta)
- ML: na página do produto, barra "Afiliados", botão **Compartilhar**, esperar 6 s, ler o input com `meli.la/...`.
- Amazon: `https://www.amazon.com.br/dp/ASIN?tag=maitww065-20`.
- Shopee: `onsinha/scripts/shopee_link.py` (ou API de afiliados, `offerLink`).
- Magalu: `https://www.magazinevoce.com.br/onsapintada/<caminho>`.
- O lint recusa qualquer link que não seja dela.

## 6. Foto
Pesquisar a imagem do produto FORA do ML (loja oficial/Google), baixar, recortar com `cut2.py` (`cut(path, th=250)` e `comp(prod, out)` sobre `onca_bg.png`). Conferir visualmente com `tools read` antes de postar: produto inteiro, sem partes cortadas, resolução ≥700 px. Registrar o sha1 da foto final em `onca_ok.txt` (o tg.py bloqueia foto sem isso). NUNCA repostar por causa de foto: corrigir editando a imagem no mesmo post.

## 7. Legenda (padrão definitivo 67314228; 3 linhas)
Tudo minúsculo. Título numa linha, com a marca quando faz parte do nome. Link em TODOS os caracteres exceto o preço antigo. Preço antigo sempre tachado "de: r$X", em NEGRITO quando de > 1,3×por e por > r$10. SEM percentual em lugar nenhum (67451043). Marketplace minúsculo linkado na última linha. Exemplo:
```
<a href="L">☆ perfume invictus victory</a>
<b><s>de: r$948,00</s></b> <a href="L">r$499,00</a>
<a href="L">mercado livre 🐆</a>
```
Rodar `lint.py` (o tg.py roda sozinho antes de enviar).

## 8. Reações
❤️‍🔥 desconto >30% e preço >r$10; 🔥 na hora para desconto >70%. Feitas pelo @onsinhabot (mesmo bot dos posts).

## 9. Postar
`python3 tg.py send FOTO "LEGENDA_HTML" THREAD` (grupo "promoções da onsinha" -1005612336690, mutado, via @onsinhabot). Tópicos (thread id): mercado 10, calçados 13, domésticos 14, farmácia 15, moda 16, pets 17, camping 18, carros 19, eletrônicos 20, viagens 21, unhas 22, makes 23, cosméticos 24, esotéricos 25, hobbies 26, serviços 27, livros 28, acessórios 29, esportes 30, bazar 131, jardinagem 35, grow 36. Item sem tópico claro vai para a categoria mais parecida (taxonomia em `data/taxonomia.json`, referência não regra). Mover post = copiar + apagar, só se ela pedir.
Depois de postar: acrescentar `titulo,msg_id` em `titulos_hoje_YYYYMMDD.csv` e `/tmp/tg_seen_all.txt`, e (se possível) o item em `data/posted.json`.

## 10. Reprovados
O radar do GitHub (`src/curadoria.py`) envia "reprovado: produto, motivo" ao chat do secret TELEGRAM_CHAT_ID; ela quer ver o que não foi postado e o motivo. A varredura manual segue a mesma ideia: anotar o motivo quando descartar algo relevante.

## 11. Falhas
Qualquer erro (ML bloqueou, link não gerado, Telegram 429): anotar no adm (-5387656596) via @curadoriapromosonsabot (quem, erro, hora). Telegram 429: esperar o retry_after.

## 12. O que não mexer
Render antigo (onsabots), `palavras.yml` e o radar ficam como estão sem ordem dela. Posts e reações no grupo sempre via @onsinhabot; avisos e tabelas no adm via @curadoriapromosonsabot; status de 10 min via @nspntdaibot.

## Checklist do revisor de imagem (obrigatorio, antes de postar, em zoom)
1. Produto inteiro, exato (modelo/cor), sem logo ou texto de promocao de outra marca.
2. Resolucao: foto final 1000x1000, fonte >= 700px.
3. FUROS INTERNOS: alcas, lacos, vaos entre pecas nao podem mostrar branco/bege do fundo antigo; devem mostrar a onca (cut2.py remove regioes brancas internas). Conferir em zoom.
4. Baixar a imagem do proprio post no Telegram e conferir de novo (nao so o arquivo local).
Defeito encontrado em 06/12 (posts wap 397 e secador 398), corrigido por editMessageMedia.

### Casos criticos do recorte (cut2.py) e teste
Casos onde o erro se repete: produtos brancos, alcas/pegadores, rotulos brancos, produtos de vidro (transparencia). Teste: `python3 onsinha/scripts/teste_cut2.py` gera /tmp/teste_cut2.jpg (alca, rotulo branco puro, produto branco, vidro) para olhar em zoom.
Resultado do teste (06/12): alca com furo OK (mostra a onca); produto branco (cinza claro) OK; vidro OK; ROTULO BRANCO PURO (255) e removido por engano como se fosse furo: nesse caso usar `cut(path,th=250,holes=False)` e conferir se alcas/vaos ficaram brancos; se houver os dois, tratar na mao. Sempre conferir em zoom.

### Sombra e vidro (cut2.py, 06/12)
- Sombra de contato: cut2 remove (shadow=True) pixels cinza-claro neutros nos 30% inferiores do objeto ligados ao fundo. NAO deixar mancha clara/cinza sob o produto. Produto branco/cinza-claro: usar shadow=False e conferir.
- Vidro (portas, tampas, copos): nunca deixar fundo branco no vidro. Passar `vidro=[(x,y),...]` (poligono do vidro em px da foto original) e o recorte deixa o vidro semitransparente (30%), com a onca visivel atras. Se nao resolver, recriar o vidro por edicao de imagem.
- Checklist do revisor de imagem, itens adicionais: (5) sombra no chao/base removida; (6) vidro semitransparente, sem branco.
- Exemplo: post 400 (air fryer bella cuccina) corrigido por editMessageMedia.

### Procedimento do vidro (regra dela 67929881/67930303)
Recriar SOMENTE o trecho do vidro e colar por cima da imagem original; o resto do produto fica intacto. Nunca regenerar o produto inteiro. O vidro deve aparecer (tom azul-acinzentado, reflexo diagonal, onca vista atras, forno/produto visivel atras), nunca sumir nem ficar branco. No cut2.py: `cut(path, th=250, vidro=[poligono do vidro], vidro_alpha=0.62)`; conferir em zoom. Exemplo: air fryer (post 400).

### Roteamento (67928404)
Secador de cabelo, chapinha, modelador de cachos e escova secadora: topico DOMESTICOS (14), taxonomia "Domesticos > Eletroportateis de cuidados pessoais" (data/config_regras.json "roteamento").

### Checklist: tampa/topo e titulo (67966429, 67967035)
- Tampa e topo do frasco/tubo INTEIROS na foto final (tampa transparente/branca/cinza some no recorte por limiar). Se a fonte for PNG com transparencia real, usar o alpha (comp direto, sem achatar em branco). Conferir o topo e a base em zoom.
- Titulo = produto + marca, so isso (ex: "shampoo john frieda"), sem linha/modelo ("go blonder"), sem abreviar marca ("jf"). Conferir contra o anuncio antes de postar.
- Causa do post 403: recorte por limiar branco comeu a tampa clara; titulo abreviado "jf" e com a linha. Corrigido por edicao (jf2.jpg).

## Regra de imagem (68174097, 68174300, 68174726)
Imagem por IA/edição VALE só se ficar fiel (material, proporção, cor, formato) ao produto real, conferido lado a lado contra as fotos do anúncio; foto de cena do anúncio pode ser isolada. Infiel = não posta (06/12: o porta temperos 406 virou porta-toalha de metal estreito, o real é prateleira de madeira larga; apagado). Comparativo anúncio x final antes de repostar.

## Proximo bot: Organizador (registrado, nao construido)
Pedido dela (68347620, 68348737): os especialistas (farmacia, makes, Zaffari, Panvel, Sephora) postam pelo bot @nspntdnichebot (secret TELEGRAM_BOT_TOKEN_ESPECIALISTAS) no adm, quando quiserem, sem respeitar slots 9:30/15:30. Um outro bot, o Organizador, vai chamar o agente de posts no horario do cronograma e mandar os links no horario. O curadoria fica so comparando preco e legitimidade.

## Regras novas (6 dez)
- Roupa: Shein, OU marca famosa (lista de referencia em config.json marcas_famosas_roupa, nao fechada), OU loja de reputacao (vendedor oficial/forte). Marca desconhecida/duvidosa reprova com motivo (68500067).
- Nike: se o site oficial da Nike estiver mais barato, usar o link Awin dela: https://www.awin1.com/cread.php?awinmid=17652&awinaffid=3175004&ued=URL_ENCODADA (padrao do onsinha/scripts/lint.py). Cupom GANHE120 nao comissionado: nunca com link de afiliada.
- Espiao varre as 33 lojas de data/lojas_shein.json as 09:30, 15:30 e 21:30 BRT (2h antes dos posts de moda 11:30, 17:30, 23:30). Teste 6/12: br.shein.com devolve captcha (risk/challenge) para o runner/curl.

## Tabelas de loja: 1x por semana (68631778)
Zaffari, Panvel e Sephora coletam so aos domingos (zaffari 01:00 BRT com envio as 5h, panvel 04:00, sephora 03:25). Os especialistas usam sempre a ULTIMA tabela postada/commitada, sem coletar de novo. Novas tabelas de loja seguem a mesma regra.

## Regras permanentes de recorte (dela, 06/12)
- So o fundo conectado a borda sai. Rotulo/embalagem/parte branca interna do produto FICA (src/recorte.py: recortar_borda).
- Interior sempre preenchido (sem onca aparecendo dentro do produto).
- Sem sombra/base branca, sem comida/acessorio fora do produto.
- Escala padrao: ~65% da moldura (comp H=W=650).
- Lola from Rio e farmacia (topico 15), nunca cosmeticos.
- Resolucao: canvas 1600x1600, produto ~1040px; foto da fonte deve ter >=1040px de altura util (galeria 2X do anuncio ou Google Imagens grande); nunca esticar miniatura (cut2.comp avisa se ampliar >1.15x).
