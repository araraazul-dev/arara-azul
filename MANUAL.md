# MANUAL de curadoria de promoções

Regras que o programa aplica a cada achado antes de postar. Este manual descreve só a curadoria. Nenhum dado pessoal, conta ou credencial entra aqui. Tudo que depende de conta (links de afiliado, bot, chaves) vem de variáveis de ambiente.

## 1. Fluxo

1. O bot leitor lê os grupos de origem (páginas públicas, sem login) a cada 5 minutos.
2. O bot revisor roda a verificação de cada achado (seção 3). A validação não é papel da Instinct.
3. Passou: posta direto, sem aprovação humana prévia. Passou com ressalva (⚖️): também posta direto.
4. Reprovou: não posta e registra o motivo.
5. A Instinct fica só com as etapas finais: foto, título e postagem, sempre no grupo mutado.
6. Todo achado vem com um link de afiliado do operador. Link que o operador já enviou com o código dele serve direto. Se o marketplace permite gerar o link por sessão logada, o programa gera (Mercado Livre). Na Amazon o programa não gera o link: usa só o link enviado pelo operador.
7. Nunca usar link de afiliado de terceiros. Nunca postar sem link de afiliado do operador.
8. O link do post é SEMPRE a oferta mais barata da internet (Mercado Livre, Amazon, Shopee, ou Nike via Awin para tênis), com o link de afiliado do operador quando existir. Zaffari, Pão de Açúcar e Panvel servem apenas como referência de preço cheio (o "de"). Nunca linkar zaffari.com.br, paodeacucar.com nem panvel.com nos posts.
9. Só postar o que o operador selecionou ou o que passou na verificação. Não repassar tudo o que aparece nos grupos.
10. A mesma promoção em mais de um marketplace: primeiro critério é a maior comissão de afiliado. Em empate, a preferência é Mercado Livre (melhor frete), depois Amazon, por último Magalu.

## 2. Âncora do "de" (preço riscado)

O "de" do post tem que vir da base própria, em uma destas fontes:

- loja oficial da marca;
- Zaffari ou Pão de Açúcar (âncoras principais, referência de preço de mercado), ou Panvel para farmácia;
- o próprio marketplace.

Lojas aleatórias não servem de âncora. Atacadão e outros atacarejos não são referência de mercado.

Regras da âncora:

- Zaffari, Pão de Açúcar e Panvel entram só como preço cheio, nunca com promoção deles. Servem apenas como referência do "de", nunca de link do post.
- A Panvel só vale pelo que é vendido pela própria Panvel (não pelo marketplace dela).
- Se o Zaffari não vende o produto (ex.: embalagem grande), a âncora Zaffari não existe. Usar loja oficial ou marketplace.
- Em maquiagem, o "de" riscado é o preço cheio da Sephora. A promoção da Sephora não elimina o item; conta só o preço cheio.
- O "de" que o vendedor inventa no próprio anúncio não vale sozinho.

## 3. Verificação

Quem executa esta verificação é o bot revisor (não a Instinct).

Reprovar quando:

- o preço é crônico: o "de" nunca foi praticado e o preço atual é o normal do produto;
- o produto é genérico sem marca, vendedor terceiro suspeito, ou há indício de réplica;
- a autenticidade do vendedor não é clara (conferir selo de loja oficial, número de vendas, avaliações e reclamações).

Aprovar com ressalva (⚖️) quando o vendedor é terceiro sem histórico ruim. A ressalva é registrada.

Só posta quando a oferta linkada está realmente mais barata que a referência de preço cheio (o "de"). Se o marketplace está mais caro que o Zaffari (ou Pão de Açúcar, Panvel, ou loja oficial), não é promoção e o item não entra.

Sem percentual mínimo de desconto. Se a queda é real, passa, mesmo com 9% ou 20%. O percentual inflado do anúncio não importa; importa o preço contra a âncora.

Critério de aprovação (operador, 05/12): promoção = preço abaixo do preço cheio da loja âncora. Não exige ser o mais barato entre lojas nem o anúncio mais barato do marketplace. Se a mesma oferta existe mais barata em outra loja confiável, o item continua aprovado e o post sai com o link da oferta mais barata (regra 7).

Queda grande de preço não é suspeita. Vendedor oficial com desconto grande aprova. O que elimina é preço crônico.

Regras da operadora (05/12):

- Perfume posta, no tópico cosméticos. Boticário, Natura, Eudora e Siàge estão liberados.
- Roupas: só da Shein. Roupa do Mercado Livre não posta.
- Anúncio sem comentários para validar o vendedor: descarta. Batendo dúvida de vendedor, checa comentário.
- A Amazon bloqueia robô: quando a página da Amazon não abre para conferir vendedor e avaliações, posta mesmo assim.
- Divergência de preço entre o post e a página não segura o post: posta com o preço do canal e registra a causa (cupom ou condição especial). Se o preço da página diverge mas continua abaixo do "de", e o "de" é crônico e compatível com outras lojas, posta igual. Se o preço real está abaixo do anunciado, posta.
- Se o preço de mercado é mais alto e o anúncio só inflou o "de", posta igual, mantendo o "de" do anúncio.
- Mesma promoção em mais de um marketplace: primeiro critério é a maior comissão; em empate, Mercado Livre, depois Amazon, depois Magalu.
- Promo do Magalu entra nos posts com o link da loja dela no Magazine Você (magazinevoce.com.br/onsapintada).
- Duplicados são checados e removidos antes de qualquer envio.
- O que passa na verificação não sobe para o grupo da operadora: só dúvida e reprovado sobem.
- Dúvida e reprovado sobem em uma linha só, sem cabeçalho, sem nota longa, sem link: "reprovado: produto, motivo".
- Origem Telegram é mais confiável: os vendedores suspeitos são os do WhatsApp.
- TUDO que puder ficar no GitHub dela fica lá. Todo código, script, config e automação novo ou existente vai pro repo dela, commitado e documentado. Nada de código só no disco ou sandbox de agente.

Preço e cor/variação devem ser lidos na página do anúncio do link usado, antes de postar. Dados de agregadores podem estar defasados: o preço ao vivo manda.

## 4. O que não postar

- Roupas do Mercado Livre. Roupa só da Shein.
- Itens sem link de afiliado do operador.
- Itens reprovados na verificação.

Duplicatas: de produtos não luxo, postar só a mais barata. Postar só quando o preço é realmente mais barato.

## 5. Tópicos

O programa precisa de uma tabela configurável nome do tópico para id da thread do grupo. Roteamento por categoria:

| Tópico | Id |
|---|---|
| General | 1 |
| mercado | 10 |
| calçados | 13 |
| domésticos | 14 |
| farmácia | 15 |
| moda | 16 |
| pets | 17 |
| camping | 18 |
| carros | 19 |
| eletrônicos | 20 |
| viagens | 21 |
| unhas | 22 |
| makes | 23 |
| cosméticos | 24 |
| esotéricos | 25 |
| hobbies | 26 |
| serviços | 27 |
| livros | 28 |
| acessórios | 29 |
| esportes | 30 |
| bazar | 131 |
| jardinagem | 35 |
| grow | 36 |

Regras de roteamento:

- Perfumes vão em cosméticos.
- Escova secadora e ferramentas elétricas de cabelo vão em domésticos, não em makes.
- Ração e itens de pet vão em pets.
- Suplementos e vitaminas vão em farmácia.
- Marca de supermercado vai em mercado; marca específica ou de perfumaria vai em farmácia. Mercado inclui arroz, feijão, papel higiênico, toalha de papel, macarrão e shampoo, condicionador e máscara de marcas de supermercado (ex.: dove, elseve, pantene, seda, clearmen, head & shoulders, tresemmé). Farmácia inclui marcas como shiseido, kérastase, mise en scène, fino, kerasys, tsubaki, wella. O programa precisa distinguir os dois tipos.
- Itens de bazar (ex.: potes e utensílios de vidro) vão no tópico bazar.
- O id do tópico é configurável; se mudar no grupo, atualizar a tabela.

## 6. Foto do post

- Foto de altíssima qualidade, centralizada, sobre o fundo padrão do grupo (arquivo de estampa no repositório).
- A foto é sempre pesquisada no Google, nunca a do anúncio. Escolher a de maior qualidade e alta resolução, oficial da marca quando existir.
- Sem selo de preço na imagem.
- Recorte limpo, rente ao contorno do produto, sem halo, sem borda branca e sem espaço em branco nos contornos, sem apagar partes do produto.
- Checagem ampliada (zoom) antes de postar quando:
  - o rótulo é branco ou reflexivo;
  - há sombra na foto;
  - o produto tem alça, pegador ou cordão (o recorte costuma falhar em partes finas);
  - o produto é de vidro ou transparente: o vidro deve mostrar o fundo através dele, e tampas e detalhes precisam ficar intactos.
- Se o recorte falhar, refazer o recorte. Corrigir a foto editando a mensagem do post, nunca apagando o post.
- Verificar o resultado visualmente antes de trocar a mídia.

## 7. Texto do post (padrao definitivo dela, 67314228)

1. Todos os caracteres em minusculo.
2. Titulo ocupa somente UMA linha.
3. Link (hiperlink) em todos os caracteres, exceto o preco antigo.
4. Preco antigo TACHADO. Usar sempre o valor mais alto: o "antes" do marketplace OU o preco cheio das lojas de referencia (zaffari, panvel, sephora), o que for maior.
5. Nao postar duplicados.
6. Titulo explica objetivamente o que e o produto, COM marca quando faz parte: "protetor solar isdin", "creme de olhos isdin", "desodorante nivea", "racao golden 3kg", "creatina growth".
7. Quando o "antes" for >30% acima do preco e o produto custar mais de 10 reais, escrever o "de: r$" em NEGRITO.
8. Valor do "antes" sempre tachado.

Formato: <a href=L>☆ titulo com marca</a> / <b><s>de: r$X</s></b> <a href=L>r$Y (nota de cupom/pix)</a> / <a href=L>marketplace emoji</a>. Sem percentual, sem copy, sem hashtag.

### 7.1 Reacoes do revisor (67316831, 67320100, 67321630)
- ❤️‍🔥 em todo post de produto com desconto acima de 30% e preco acima de r$10 (ao postar e retroativo).
- 🔥 NA HORA em todo post com desconto acima de 70% (ao postar ou ao detectar).
- 🔥 no MAIOR desconto absoluto em R$ de cada periodo: as 12h (maior da manha), as 18h (maior da tarde), as 23:59 (maior da noite - horario escolhido, ela nao definiu). Um 🔥 por periodo, so no grupo de promocoes.

## 8. Correções e apagar

- Correção de foto: sempre editar e substituir a mídia por uma nova, nunca apagar e repostar.
- Correção de foto ou legenda é edição da mensagem existente. Não apagar e repostar, salvo pedido explícito do operador.
- Mover um post de tópico é: copiar ao novo tópico e apagar o original, só por pedido do operador.
- Nada é apagado sem confirmação do operador.

## 9. Operação

- O leitor e o revisor rodam a cada 5 minutos sobre páginas públicas. Evitar varredura em conta logada; se for preciso, no máximo a cada hora.
- Leituras de grupos de WhatsApp, quando existirem, rodam 3 vezes por dia (9h, 15h e 21h, horário de São Paulo). O operador quer os links dos achados, não um resumo.
- O programa não gasta dinheiro nem cria assinatura ou conta sem aprovação do operador.
- A planilha de marcas (tabela do Notion) não faz parte do projeto; o conteúdo foi apagado a pedido da operadora e nenhum bot a usa como entrada.
- A tabela de lojas cresce só por achado incidental: quando um bot checa o preço de uma promoção e outra loja aparece no caminho (ex.: a Drogasil), a loja é anotada. Nada de pesquisa massiva de lojas ou marcas.

## 10. Reutilização por grupo

- A arquitetura é reutilizável em outros grupos, inclusive gringos. Nada específico de um grupo fica fixo no código; tudo vem de uma configuração por grupo.
- A configuração de cada grupo define: idioma do texto dos posts, moeda e formato de preço, canais de origem, lojas âncora do "de", domínios de marketplace e de lojas conhecidas, categorias e subitens dos tópicos, token do bot e chat do grupo.
- O código (leitura, deduplicação, verificação mecânica, postagem, lembretes, organização) é o mesmo para todos os grupos. Um grupo novo é uma configuração nova, sem alterar o código.
- Os textos que o bot escreve (veredito, avisos, cabeçalhos) vêm de um dicionário por idioma, com português do Brasil como o primeiro idioma.
- Os critérios do operador valem em qualquer grupo: promoção é preço abaixo do preço cheio da loja âncora, a seleção final é do operador, e nada é gasto nem criado sem aprovação.

## 11. Organizador

- O organizador coleta as promoções aprovadas, tanto as dos grupos quanto as dos bots de tópico, e decide o destino de cada uma.
- Erro de preço ou últimas unidades: posta na hora.
- Todo o resto entra na fila e sai no horário do tópico, conforme o cronograma de 3 turnos em cronograma.md (horário de São Paulo).
- 15 minutos antes de cada horário, o organizador entrega à Instinct a lista de produtos da categoria, acumulada desde as 23h30 do dia anterior.
- Cada entrega vai para data/digest.json e fica em data/digest_historico.json. Os urgentes ficam em data/urgentes.json.
- A Instinct prepara fotos e títulos e faz a postagem, sempre no grupo mutado.

## 12. Lembretes

- O bot de lembretes lê os grupos de promoção do WhatsApp em três janelas sorteadas todo dia: entre 5h e 6h, entre 11h e 12h e entre 17h e 18h (horário de São Paulo), e lista tudo que foi postado no turno anterior.
- O bot também chama a Instinct a cada 15 minutos para recortar fotos dos produtos da próxima entrega.
- Os recortes aprovados vão para um banco de imagens (TeraBox ou o próprio grupo), e um produto que volta à promoção reaproveita o recorte já aprovado.

## 13. Notificações

- A função pedida é só uma: notificação por palavra-chave para cada inscrito. O inscrito cadastra as palavras dele e recebe aviso quando uma promoção bate numa delas.
- O bot antigo (Render) continua exatamente como estava. A função nova é um módulo mínimo e isolado no GitHub da operadora e não substitui nada do fluxo existente: /start, /onsaronrona, /hot e /all ficam com o bot antigo.
- O módulo novo testa só com token de teste, nunca com o token do @onsinhabot enquanto o Render estiver ativo. Integração só depois de provado e aprovado pela operadora.
- Enquanto não houver aprovação, o módulo fica pausado (ativado: false no config).
- O módulo novo só entra no lugar do bot antigo quando igualar o /start dele em tudo: foto da onça, mensagem de boas-vindas e todas as funcionalidades (/onsaronrona, /onsinhaonline, /tarot, /ururu, /temis, /malu, /ratazano, /single). Referência visual: docs/referencia/start_bot_antigo.jpg.

## 14. Recaps

- Quatro posts por dia: ao meio-dia o recap da manhã, às 18h o recap da tarde, à meia-noite o recap da noite e, também à meia-noite, o recap do dia, somando todos os descontos do dia.
- Todo sábado ao meio-dia, o recap da semana, somando quantas promoções foram economizadas na semana.
- Recaps baseados nas listas de mercado: a lista semanal (comida, sabonete e itens de uso semanal), a lista quinzenal (pasta de dente, refrigerante e similares) e a lista mensal (shampoos, condicionadores, produtos de limpeza e itens que demoram mais para acabar). O bot posta o recap da semana, o da quinzena e o do mês de cada lista.
- Recap trimestral (68480490): em mar, jun, set e dez, somando as listas mensais do trimestre (meses sugeridos; ela confirma).
- Proposta pendente de confirmacao: recap do dia as 00h15 (e nao 00h junto com o da noite). Recaps ficam com o @onsinhabot (68474625).
- Em junho e em dezembro, o recap do semestre, somando os descontos das listas mensais do semestre.
- Em dezembro, o recap anual, somando as doze listas mensais do ano.

## 15. Documentador

- Projeto paralelo, separado da curadoria de promoções.
- O robô roda na conversa do morcegueta e, a cada 1 hora, documenta só as instruções e ordens de projeto que a operadora der.
- Não documenta conversa fiada, desabafo, curiosidade ou devaneio.
- Organiza tudo por projeto.
- Objetivo: a operadora nunca mais precisar mandar revisar a conversa inteira; qualquer esquecimento se resolve consultando o documento.
- Destino do documento, fonte dos dados e chave de API: a definir.

## 16. Tabela de preços

- Estrutura simples, 3 colunas: produto, marca, preço. Sem tipos, provas, tópicos ou metadados.
- Finalidade: referência de preço para comparar os valores do dia; o bot revisor compara o preço do achado contra ela.
- O bot da tabela atualiza os preços todo dia entre 4h e 5h (horário de São Paulo), antes do post das 5h-6h do cronograma.
- Depois da atualização, a tabela é entregue a três consumidores: o bot do tópico farmácia, o bot do tópico mercado e o bot revisor.
- A lista de produtos fica no repo (data/produtos.json); o preço vem das checagens no Zaffari e na Panvel. Sem vínculo com a planilha de marcas do Notion.

## 17. Moda

- O bot de moda checa as lojas listadas nos favoritos da Shein da operadora (data/lojas_shein.json), 3 vezes ao dia.
- Cada checagem roda em horário sorteado, até 1 hora antes de cada slot de posts de moda do cronograma (os posts de moda saem 15 minutos antes do horário de postagem).
