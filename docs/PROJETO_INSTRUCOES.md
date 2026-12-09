# Projeto de promoções: instruções do projeto (documentador)

Só instruções de projeto, organizadas por bot. Atualizado de hora em hora a partir do que a Maitê pede. Última revisão: 07/12/2026 03h BRT.

## Parte 1: grupos e validade (já roda)
- Checa os grupos de promoção, a validade das promoções e reposta quando preciso.

## Parte 2: especialistas (um robô por tópico)
- Cada especialista rastreia só o seu nicho. Hoje só a API da Shopee; Amazon depois; Mercado Livre não terá.
- Mandam o que acharam ao REVISOR, que posta no grupo se aprovado (ou rejeita).
- A lista de produtos por tópico diz o que procurar (arroz, feijão, macarrão etc).
- Sem filtro de marca em nenhum especialista. Só o organizador de mercado usa marcas.
- Tópicos novos: viagens (21) e serviços (27) também têm especialista.

## Parte 3: ORGANIZADOR
- Organiza promoções dos grupos e dos especialistas.
- Fura-fila: diferença absurda de preço (erro de preço) ou últimos produtos em super promoção. Posta na hora.
- As demais entram na fila pelo cronograma de 3 turnos (manhã, tarde, noite).
- 15 min antes do horário de cada categoria entrega a lista do que será postado nela (desde as 23:30 do dia anterior).
- A cada 30 min organiza os links por categoria e manda ao agente só a lista da próxima categoria.
- Com a lista, o agente recorta imagens, põe títulos e posta.

## Parte 4: AVISOS
- Avisa o agente quando há tarefa: a cada 15 min para gerar imagens.
- 3x ao dia (horário sorteado todo dia) manda ler os grupos de promoção do WhatsApp: 5h-6h (noite), 11h-12h (manhã), 17h-18h (tarde).
- Banco de imagens: reutilizar recortes corretos (produto repete).

## NOTIFICAÇÕES (reações)
- Fura-fila: reage com 🔥. 12h: 🔥 no post mais barato da manhã. 18h: 🔥 no de desconto mais agressivo da tarde (noite igual).
- Mais de 30% de desconto em produto acima de R$10: ❤️‍🔥.
- Problema: reação de bot talvez não valha, só a dela. Achar solução (ex: encaminhar ao onsinhabot).

## RECAPS
- 4 posts por dia: 12h (manhã, soma dos descontos), 18h (tarde), 0h (noite) e recap do dia.
- Sábado 12h: recap da semana (quanto economizou).
- Listas de supermercado fictícias (ela vai mandar): semanal, quinzenal, mensal. Recaps semanal, quinzenal e mensal usam essas listas.
- Semestre (junho e dezembro): soma dos mensais. Dezembro: recap anual (12 listas).

## DOCUMENTADOR
- A cada 1h documenta aqui só as instruções de projeto (sem desabafo, sem curiosidade), por projeto.

## Cronograma (BRT)
5h carta do dia; 5h-6h tabela Zaffari/Panvel (randomizar); 6h bazar>farmácia>pets; 6h30 mercado; 7h domésticos; 7h30 eletrônicos; 8h esportes; 8h30 cosméticos; 9h livros; 9h30 makes; 10h grow>jardinagem; 10h30 serviços>hobbies; 11h viagens>camping>carros; 11h30 esotéricos>unhas>calçados>acessórios>moda. Às 12h e 18h repete (12h mercado>farmácia>pets; 12h30 bazar; demais iguais), até 23h30.

## Regras gerais
- Grátis: nenhuma API paga. Todo link postado é afiliado dela. Sem de/por real, não posta.
- Não repostar; correção de foto só por edição.

## Atualizações 07/12 03h BRT
- Recaps de lista (semanal, quinzenal, mensal) pausados: ela mesma monta a lista de mercado depois. Recaps de manhã, tarde, noite e dia seguem.
- Tabela Zaffari/Panvel: mantém como estava, vale a mais recente, 1x por semana.
- Reações e todos os bots devem rodar no GitHub dela (nada em script local). Regra ❤️‍🔥: 30% de desconto até R$50, 50% acima. 🔥 em desconto >70% e no maior desconto do período.
- Nunca antecipar o horário de postagem (nada de "fingir que postou na hora").
- Especialistas devem usar o histórico de compras dela (Shopee e Mercado Livre) como base de gosto, sem custo e sem repostar. Falta o export dos pedidos.
- Gatilhos autônomos: os crons do GitHub não disparam. src/maestro.py roda dentro da auto-cadeia do keepalive (10 min) e dispara organizador, avisos (após 00h05 BRT), reações (12h/18h/23:59) e especialistas (30 a 5 min antes do slot, um por vez), sem agente e sem custo.

## Prompts de imagem e titulo (07/12)
- prompts/imagem.md e prompts/titulo.md sao a fonte unica das regras de foto e titulo. O pipeline/agente le os dois a cada slot (tambem o revisor). Foto do anuncio ruim: Google Imagens, maior resolucao, so fundo externo removido.

## Meta de volume (07/12, via Maitê)
- Alvo: 10 promoções por slot de 30 min, as 10 melhores dos candidatos dos especialistas (melhor de/por real, foto limpa, categoria do slot).
- Sem falsear preço/desconto, sem gasto. Link sempre o dela (Shopee gerar_link_shopee, Amazon tag, ML meli.la, Shein onelink).
- Candidato descartado por foto: reprocessar com Google Imagens (maior resolução). Sem preço de comparação: checar Google (src/google_preco.py).
- Registrar por slot: quantos saíram e o que bloqueou o resto (foto limpa, ML sem meli.la, Shein sem onelink).

## Filtro, dedupe e limites de acesso (07/12, via Maitê)
- Dedupe por ID de produto (ASIN, MLB, ID Shopee) em todos os canais/tópicos e entre os slots do dia, além de oferta (de/por) e título. Trava com ledger gravada ANTES do envio.
- Revisor/curadoria reprova SÓ quando comprovadamente não é promoção de verdade. Falta de referência, falha de consulta ou link que não abre NÃO reprova (só 404/410). Item sem referência fica aprovado sem "de"; só posta com "de" real (post do grupo > anúncio > Google > histórico), nunca inventa preço.
- O nome do produto para buscar referência vem da linha do produto, não da chamada em maiúsculas.
- Mercado Livre: nenhum acesso automático (navegador, páginas, preço). ML só com links meli.la dela já prontos.
- Amazon: acesso no máximo 1 lote a cada 30 min; para em throttling/captcha/bloqueio.
- AliExpress: loja conhecida (ela é afiliada). Links s.click.aliexpress.com gerados pelo gerador do portal de afiliados dela (portals.aliexpress.com, Link Generator), por navegador em nuvem.

## Reprovados, nao-posts e slot vazio (07/12, via Maitê)
- Reprovados nao geram mensagem por item: vao para data/reprovados_log.jsonl e sai no maximo 1 resumo por slot no grupo adm (data/reprovados_resumo.json).
- Todo item aprovado que nao foi postado tem o motivo gravado em data/naopost_log.jsonl (duplicado, ML sem acesso, foto, sem link).
- Nunca fechar slot vazio: sem entrega util do organizador, buscar candidatos nos pools dos especialistas (Shopee, AliExpress via portal, Amazon em lote), ate 10 melhores com foto.
- Foto sempre com fundo externo removido; foto rejeitada por qualidade: Google Imagens (mesmo modelo). Relogio: pulseira nunca cortada.
- Varredura Shein (aprovada): data/shein_varredura.json, 31 lojas, itens com selo >=40%; lista nao traz "de" real, so por e %.



## Atualizações 09/12 (BRT)

### Fila de afiliados: roteamento e cota
- COMPRADOS → tópico 16 do grupo onsa pintada (t.me/xXonsinhapintadaXx/16). FAVORITOS → grupo promoções da onsa (82328774).
- Cota: 75 itens/dia, 5 por hora; manhã 8-12h, tarde 13-17h, noite 18-22h BRT (82283171/82288790/82289098/82290332). Quando ela cobrar atraso, completar a cota sem esperar o ritmo de 5/hora (84849530).
- Sex shop: pular e listar (82294685); marcar sexshop=SIM nos CSVs de afiliados; cuidado com falso positivo (lote 3b corrigiu). Sem itens religiosos cristãos.
- Ela mesma pode postar: quando pedir, mandar SÓ a lista de links de afiliada dos itens que já deveriam ter sido postados, sem texto extra (84859459/84860192).
- NÃO apagar/repostar posts errados sem ok explícito (84793369 "NAO").
- Fila PAUSADA desde 09/12 10:44 BRT (84781353); retomar só quando ela mandar.

### Fotos (vale sobre regras antigas)
- Fonte: foto original do anúncio OU busca reversa do mesmo produto em ALTA resolução (84845358/84845677). NUNCA etiqueta/selo/logo/watermark Shopee (84846094). Em foto pesquisada: sem mãos, sem infográfico.
- PROVAS pra ela ANTES de qualquer post ou troca de foto (84849939/84859100); nada aplicado sem ok explícito dela (85068373/85072142).
- Sem foto boa achada: pula o item, não posta com a original ruim (84796522).
- Recorte: remover SÓ o fundo; produto inteiro; manter dimensão/proporção original (82369872/82370235); bordas limpas; mão que segura o produto fica na foto (82365103); nivelar item torto sem distorcer (fluxo tigela v14).
- Antes de editar, confirmar o produto do post PELO TÍTULO; nunca aplicar foto de produto parecido (85086130: tigela tibetana foi parar no post da tigela de quartzo).
- editMessageMedia SEMPRE com o campo caption: a API do Telegram APAGA a legenda se ele for omitido (incidente 85059500). Correção de foto só por edição, nunca repostar.

### Legenda (padrão 67314228)
- Tudo minúsculo; título "☆ o que é + marca" ≤30 chars, sem modelo/linha, marca sem abreviar (67967035). Exceções: potência em eletrodoméstico/eletroportátil, peso em ração pet, creatina e whey (67981278/67981784/67982362).
- "de: r$X" tachado; negrito só se de>1,3×por e por>R$10; SEM percentual; link em tudo exceto preço antigo; marketplace minúsculo linkado com 🐆 dentro do link (linha 3, sem colchetes).
- "de" de links manuais: o desconto que ela informar (de = por/(1-%)); ou das tabelas Zaffari/Panvel/Sephora quando ela mandar (77935137).
- Reações: ❤️‍🔥 >30% (R$10-50) ou >50% (>R$50); 🔥 >70% na hora. Abaixo de R$10 sem ❤️‍🔥. Engine de reações não "corrigir" quando vazia abaixo do limiar.

### Tópicos (correções 08/12)
- Checar categoria contra a lista dela antes de postar (77953434; lista categoria→tópico enviada por ela em 77956165).
- shampoo → farmácia; pote/panela/frigideira/tábua/copo stanley → bazar; cafeteira/moedor → domésticos; cabelo (secador, chapinha, modelador, escova secadora) → domésticos (14).
- Esotéricos: prioridade cristais, palo santo, sálvia branca, incensos massala/nag champa/satya (82360374).

### Vitrine (projeto novo, 09/12)
- Vitrine de afiliada: docs/vitrine/index.html no repo arara-azul; publicação GitHub Pages (toggle admin pelo agente do domínio); ela edita o index e manda o arquivo pronto para substituir.
- data/vitrine_shopee.csv: imagem/preço dos 332 comprados Shopee via workflow vitrine_shopee.yml (API afiliados, productOfferV2; 86 itens sem imagem na API). Só link_afiliado e imagem importam pra ela.
- Colisões de link_afiliado (mesmo shortlink em produtos diferentes): corrigir via generateShortLink da API Shopee a partir do link_original, NUNCA abrindo PDP no navegador (85045701). 100 links/200 linhas corrigidos em 09/12; 90 colisões AliExpress fora do escopo.
- Modo ?editar=1 do index guarda remoções só no navegador dela: item que "saiu da vitrine" precisa ser removido no fonte (repo) também.

### Nutrify (09/12)
- Histórico de compras está na Amazon (85046468). Amazon bloqueada no navegador Instinct: levantar via emails de pedido no Gmail. Comprados conhecidos: b12 (post 409), magnésio (762), e pedido de 09/12: zinco 60 caps, Complexo Mag 5 90 caps, Vit B Complex 60 caps.

### Infra
- Cadeia do keepalive (maestro) morreu 07/12 ~22h UTC: especialistas e reações do repo não disparam sem ela; religar a auto-cadeia.
- @onsinhabot ESTÁ no grupo onsa pintada (84857075) — checagem de "left" por API estava errada.
- Falha de reação ❤️‍🔥 em lote (763-772): tratar retry/rate limit no tg.py e reaplicar.

Ultima revisao: 09/12 11:47 BRT
