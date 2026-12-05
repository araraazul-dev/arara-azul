# Índice interpretado do registro vivo

Índice por tema das decisões e pedidos da operadora, com literal, referência (id/hora GMT), status e dependência. Atualizado a cada revisão horária. Última atualização: 5 dez 2026, 14h58 GMT.

## Bots e funções

- **Bot 1, leitor dos grupos de promoção: lê os 6 canais t.me a cada 5 min e checa preço/vendedor/comentário** — literal: "a gente já tá fazendo então o que vai ficar lendo os grupos de promoções" (5 dez 6:18 GMT). Status: feito. Depende de: GitHub dela.
- **Bot 2, lembretes no grupo 3x/dia** — literal: "mandar lá naquele grupo um lembrete para ti três vezes ao dia" (5 dez 6:18:51 GMT). Status: feito. Depende de: GitHub dela; DIVERGÊNCIA A CONFIRMAR: spec da morcegueta (83-96) diz 4 lembretes com turnos sorteados 5-6h/11-12h/17-18h + 15 min de imagens + banco de imagens.
- **Bot 3, tabela de preços Zaffari/Panvel toda manhã, lista às 5:30** — literal: "O terceiro bot, ele vai todas as manhãs fazer uma tabela de preços dos produtos do Zafari e da Panvel... te mandar uma lista às 5:30 da manhã" (5 dez 6:19:59 GMT). Status: feito. Depende de: GitHub dela; confirmar se o "tabela 4h" implementado bate com a lista das 5:30.
- **Bot 4, pesquisa nos grupos e marketplaces com chave API da Shopee (Amazon em breve)** — literal: "ele vai fazer uma pesquisa tanto nos grupos de promoções quanto nos marketplaces em geral. Na Shopee a gente tem chave API" (5 dez 6:21:37 GMT). Status: feito parcial. Depende de: GitHub dela; confirmar chave da Amazon quando sair.
- **Bot 5, produtos do Telegram sem relação com Zaffari/Pão de Açúcar (carros e o resto)** — literal: "mais um bot rodando pegando os produtos do Telegram que não tem relação com o Zafari" (5 dez 6:22:46 GMT). Status: feito. Depende de: GitHub dela.
- **Bot 6, organizador: organiza outputs por tópico e horário, 3 turnos, listas prontas 6:55/11:55/17:55, chama ela** — literal: "ele pega todos os outputs de todos esses bots... organizado por tópico... Às 6:55 esse bot tem que ter uma lista de tudo que ele vai postar no próximo turno" (5 dez 6:23:57 e 6:24:32 GMT). Status: feito. Depende de: GitHub dela.
- **Bot de notificações 🔥/❤️‍🔥 e notificação por reação para produtos em negrito** — literal: "Eu quero criar uma reação, então, para todos os produtos que a gente deixa em negrito" (morcegueta 83-96; 4 dez 12:20:55 GMT). Status: pendente. Depende de: Main.
- **Bot de recaps: 4 posts/dia, semana, quinzena, mês, semestre (jun/dez), anual (dez)** — literal: spec da morcegueta (morcegueta 83-96). Status: pendente. Depende de: Main; regras: só uma variante por produto (4 dez 11:44:14); semanal só mercado/farmácia/bazar (3 dez 13:36); só posta quando a economia somada supera o mercado (2 dez 4:52:32); comparativo pelo preço cheio (4 dez 2:21:17).
- **Bot de notificação por palavra-chave: POR INSCRITO, cada inscrito envia a própria palavra-chave ao bot e recebe os posts com ela** — literal: "A pessoa que define a palavra-chave, meu amor... ela fala uma palavra-chave para o bot e o bot fica encaminhando todos os posts que tem aquela palavra-chave" / "Eu não tenho palavras-chave... Cada inscrito vai enviar a palavra-chave que quer monitorar" (áudios 13:44:28 e 13:48:59 GMT; origem 2 dez 6:58 e 13:17-13:21). Status: errado. Depende de: Main (o palavras_chave.py de hoje está com lista pré-programada; refazer por inscrito).
- **Bot de revisão horária da conversa: de hora em hora revisa e documenta tudo** — literal: "eu vou fazer um grupo, tu vai colocar um bot nesse grupo para de uma em uma hora revisar a nossa conversa" / "O bot que revisa toda a nossa conversa a cada uma hora e documenta tudo que é importante" (13:46:32 e 11:00:39 GMT). Status: feito por agente Instinct, não no GitHub. Depende de: Main; ela vai criar o grupo; meta: migrar para bot no GitHub.
- **Bot conversor de links em afiliado com mensagem de boas-vindas; converter é UM comando dentro dele** — literal: "Tu não consegue fazer um bot no Telegram que converte os links para mim?" / "transformar um link em um desconto vai ser um comando dentro dele e não a única coisa que ele faz" (4 dez 2:14:08; 2 dez 3:00:05 e 5:15:27). Status: não confirmado. Depende de: Main (código do onsinhabot não localizado).
- **Paridade PT/EN: toda atualização sai no OncinhaBot (PT) e no OncinhasBot (EN); o bot gringo é exatamente igual ao brasileiro** — literal: "toda atualização no OncinhaBot a gente posta na versão português... e na versão em inglês" / "Tudo que tu faz no brasileiro, tu faz no gringo também." (5 dez 10:58:59; 4 dez 2:11:00). Status: não confirmado. Depende de: Main.
- **Lista oficial dos 9 bots (a que ela acompanha): 1 Organizador, 2 Tabela, 3 Especialistas por tópico (Shopee primeiro), 4 Revisor, 5 Lembretes, 6 Notificações, 7 Recaps, 8 Documentador, 9 Repost inglês** — literal: lista colada por ela (Telegram 14:42:50 GMT) (Telegram 14:42:50; adm 272). Status: feito (lista definida; status marcado: 4 e 5 feitos, 6 em andamento). Depende de: builder/Main implementam o resto.
- **Status dos 9 bots a cada 10 min: tachado = feito, negrito = fazendo, normal = falta** — literal: "quero atualizaçao desses bots acima" / "a cada 10 minutos" / "vai deixar tachado oq ja foi feito, negrito oq ta fazendo e normal oq ainda falta" (morcegueta 262/263; Telegram 14:42:14). Status: feito (1º status novo formato: adm 272). Depende de: Main.
- **Render onsabots antigo fica LIGADO: era ele quem postava no @promosdaonsa (suspender parou os posts); bot novo do GitHub pausado (ativado:false, run cancelada), código guardado, reativa com ativado:true + 1 dispatch** — literal: "volta meu bot ao que tava antes e vai fazer os especialistas" / "pq nenhum post ta sendo feito mais?" / "ele tava perfeito antes" (adm 273/268; saga 14:00-14:54 GMT). Status: feito (Render Live e em poll 14:54; free tinha dormido). Depende de: Main.
- **Especialistas por tópico, Shopee primeiro: próximo trabalho depois de restaurado o bot antigo** — literal: "vai fazer os especialistas" (adm 273; item 3 da lista 14:42:50). Status: fazendo (builder, 14:54 GMT). Depende de: builder.

## Regras de curadoria

- **Só posta com link de afiliada dela; nunca link de afiliado de terceiros** — literal: "tu nao ta postando sem meus links ne" (voz 58784306). Status: feito. Depende de: pipeline.
- **O link do post é a oferta mais barata; Zaffari/Pão de Açúcar só referência do "de", nunca linkados** — literal: "estar em promoção" = abaixo do preço cheio da âncora (58926875). Status: feito. Depende de: pipeline.
- **Preço crônico descarta; desconto grande não é suspeita; promoção de outra loja não elimina** — literal: "nao eh so pq a magalu vende q nao eh promo real" (61774977). Status: feito. Depende de: pipeline.
- **Magalu: loja dela criada, links convertidos para magazinevoce.com.br/onsapintada; "agora entra" nos posts (A CONFIRMAR)** — literal: "agora entra" (adm 251; loja 13:15 GMT). Status: pendente de confirmação. Depende de: ela confirma; Main aplica.
- **Perfume POSTA, tópico cosméticos (veto cancelado); Boticário/Natura/Eudora/Siàge liberados** — literal: "PASSA PERFUME SIM KRLH" (adm 230; veto cancelado adm 169-182 12:55; revogação 12:24). Status: feito. Depende de: pipeline.
- **Roupa do Mercado Livre não posta; roupa só da Shein** — literal: "nao posta roupa do ML" / "so da shein" (adm 212/214). Status: feito. Depende de: pipeline; pend: tênis entram? (leitura: não).
- **Anúncio sem comentários para validar o vendedor: descarta** — literal: "sem comentario descarta" (adm 239). Status: feito. Depende de: pipeline.
- **Amazon bloqueia robô: quando não der para conferir vendedor/avaliação, posta mesmo assim (ela só clica em vendedor oficial)** — literal: "pode postar mesmo assim, que todos os que eu estou clicando são vendedor oficial" (adm 139). Status: feito. Depende de: pipeline.
- **Origem Telegram = vendedores decentes; suspeita maior nos de WhatsApp** — literal: "Os mais suspeitos são do WhatsApp, esses do Telegram eles colocam tudo vendedor decente." (adm 140). Status: feito. Depende de: pipeline.
- **Divergência de preço canal x ao vivo: posta com o preço do canal, não sobe para ela; se diverge mas segue abaixo do "de" crônico compatível com outras lojas, posta igual** — literal: "posta igual a pessoa postou" / "Tu posta igual, caralho." (adm 186-200; áudio 236). Status: feito. Depende de: pipeline.
- **"De" inflado: se o preço final está abaixo do mercado, posta mantendo o "de" do anúncio** — literal: "pode postar igual porque é promoção igual" / "e mantém o antes do anúncio" (adm 161/162). Status: feito. Depende de: pipeline.
- **Prioridade de marketplace: 1º maior comissão; empate ML, depois Amazon, depois Magalu (frete)** — literal: áudios adm 169-182 (5 dez 12:55 GMT). Status: feito. Depende de: pipeline.
- **Falsificável: checar comentários do anúncio antes de subir dúvida** — literal: áudios adm 169-182 (5 dez 12:55 GMT). Status: feito. Depende de: pipeline.
- **Avaliação mostra o "de" e o preço em outros sites; título tem que identificar o produto** — literal: "quanto era antes?" / "e qto ta em outros sites" / "isso q vc tem q avaliar" / "kit premium pra cabelinho eu nem sei oq é" (adm 255-258). Status: pendente de formato. Depende de: Main propõe, ela confirma.
- **Vereditos sobem em UMA linha: "reprovado: produto, motivo"; o que passa não sobe, só exceções; dedupe antes** — literal: "eu ja disse q post q nao passa eh uma linha so q mands" / "so o motivo e o produto" (adm 245/246/219/220). Status: feito. Depende de: pipeline.
- **Não divulga remédio; cupom GANHE120 (Nike) não comissionado, proibido com link de afiliada** — literal: status Awin 12:53 GMT (5 dez 12:53). Status: feito. Depende de: pipeline.
- **Linha de veredito: não responder "não achei em outros sites" sem pesquisar direito** — literal: "como nao achou em outros sotes? wap é famosa. procura direito" (adm 261). Status: feito. Depende de: pipeline; melhoria proposta (Buscapé/Google Shopping público) é leitura da Main, pend.

## Afiliados

- **Awin: Nike BR APROVADA 04/12; Azul BR e Panvel BR rejeitadas; pendentes adidas BR, PUMA BR, Decathlon BR, L'Occitane BR, SHEIN UK, SHEIN US; Rakuten sem novidade** — literal: relato da Main lido do Gmail + painel (5 dez 12:53 GMT). Status: feito (status). Depende de: Main monitora e-mails.
- **Parceiro Magalu: loja criada (nome sem acento, área Utilidades domésticas); MEI não serve, só PF; dados de recebimento pendentes (mínimo R$50, pagamento dias 4 e 19, INSS 11%)** — literal: "Então faz o cadastro para mim como afiliada na Magalu." (morcegueta 166; loja 13:15 GMT). Status: feito (loja); pendente (recebimento). Depende de: ela passa PIS/conta quando tiver.
- **Aprovações Awin/Rakuten chegam por e-mail: ler o Gmail dela** — literal: "awin e rakuten é só ler no email" (morcegueta 165). Status: feito. Depende de: Main lê o Gmail.

## Lojas e âncoras

- **Âncoras do "de": loja oficial da marca, Zaffari (mercado), Panvel (farmácia), o próprio marketplace; em makes, preço cheio Sephora** — literal: regra registrada (seção Âncora do MANUAL). Status: feito. Depende de: pipeline.
- **Atacadão e atacarejos NÃO servem de referência de mercado** — literal: regra registrada (MANUAL seção 2). Status: feito. Depende de: pipeline.
- **Drogasil é boa fonte de fotos** — literal: "a Drogasil tem fotos muito boas" (voz 59046610). Status: feito. Depende de: pipeline.

## Fotos

- **A foto é sempre pesquisada no Google, nunca a do anúncio; maior qualidade e alta resolução, oficial da marca quando existir** — literal: regra permanente de fonte de imagem (63475940; redação final 13:18 GMT). Status: feito. Depende de: Main (foto Google + recorte ainda depende dela).
- **Recorte limpo: atentar a contornos e espaços brancos (perfumes saíram com caixas bugadas); sem halo; sem apagar partes; zoom em rótulo branco/reflexivo, sombra, alça, vidro** — literal: regras de foto (63474617/63475112/63475405). Status: feito. Depende de: pipeline.
- **Foto centralizada no fundo padrão, sem selo de preço; correção sempre por edição, nunca apagar o post** — literal: regras permanentes (áudio 114 e regras de post). Status: feito. Depende de: pipeline.
- **Caso Veja: a foto boa de ontem era do anúncio da Amazon em alta resolução; linha Pro Line não existe no site da marca** — literal: "veja qual foi sua fonte ontem" (adm 150-155). Status: feito (resolvido). Depende de: regra nova "nunca do anúncio" supera esse caso.

## Notificações

- **3 a 5 notificações por dia, o sistema escolhe** — literal: "Coloca para o sistema escolher entre três a cinco notificações por dia." (2 dez 4:00:58). Status: não confirmado. Depende de: Main.
- **Notificação por palavra-chave é por inscrito (ver Bots); notificação por reação para negrito; opção de melhores ofertas do dia** — literal: "a pessoa seleciona as melhores ofertas do dia" (4 dez 12:20:55). Status: pendente. Depende de: Main.
- **Notificações por palavra-chave do onsinhabot têm que estar num bot do GitHub** — literal: "as notificações por palavra chave do @onsinhabot tbm tem q estar num bot do github" (morcegueta 253). Status: pendente. Depende de: Main (bot criado, modelo errado, refazer).

## Quem faz o quê

- **Main (Instinct) lê e responde as mensagens dela; bots do GitHub NÃO leem nem respondem ela** — literal: "ler as minhas mensagens e me responder é o que tu que tem que fazer" (13:46:07 GMT). Status: feito. Depende de: Main.
- **Status só do andamento dos códigos; ler grupos, vigiar ofertas e varredura não podem depender da Main** — literal: "o status deveria ser do andamento dos codigos so" / "ler os grupos nao pode depender de vc" (13:37:45 GMT). Status: em migração. Depende de: Main → GitHub.
- **TUDO que puder ficar no GitHub dela fica lá: código, script, config e automação, novo ou existente, commitado e documentado; nada só em disco/sandbox** — literal: regra permanente (áudio 63609185, 13:54 GMT). Status: em migração. Depende de: builder inventaria e sobe.
- **Independência mínima de IA/tokens: "eu não posso depender de ti para isso"** — literal: "eu te mandei fazer tudo isso pra nao queimar" (13:48:06; 13:29 GMT; morcegueta 254). Status: em migração. Depende de: Main; ainda dependem: WhatsApp, foto Google, meli.la, e-mails Awin/Rakuten.
- **12 horas por dia programando os bots** — literal: "tu vai aumentar a quantia de horas para 12" (11:32:06 GMT). Status: não confirmado. Depende de: Main.
- **Autonomia: confirmar rápido o que precisa dela; não esperar aprovação no que dá para fazer sozinha** — literal: "oq eh p eu confirmar vc nao confirma" / "oq vc pode fazer sozinha vc fica 5h esperando minha aprovação" / "enfia no cu essas duvidas" (Telegram 13:50:23/13:50:36; adm 274). Status: feito (regra permanente). Depende de: Main/agentes.
- **REVOGADO: NÃO enviar relatório de erro para a Instinct, a menos que ela peça de novo (antes: escrever relatório quando ela explodir)** — literal: "nao quero" (resposta à pergunta se enviava relatório) (Telegram 63629937, 14:03 GMT (revoga 13:50:54/13:51:10)). Status: revogado. Depende de: Main.

## Pendências

- **"agora entra": promo do Magalu entra nos posts com o link dela?** — literal: "agora entra" (adm 251). Status: pendente. Depende de: ela confirma.
- **"Pausado": o que está pausado (11:15)?** — literal: "isso daí está pausado. Está pausado." (5 dez 11:15:02 GMT). Status: pendente. Depende de: ela/Main esclarecem.
- **Tênis entram na regra "roupa só da Shein"?** — literal: interpretação: não (ela aprovou fila/puma) (adm 212/214). Status: pendente. Depende de: ela confirma.
- **Formato estendido da linha de veredito com "de" + outros sites** — literal: proposta da Main (adm 255-258). Status: pendente. Depende de: ela confirma.
- **Lista de bots com funções para apresentar a ela** — literal: "tu vai listar aquela lista de bots que eu te falei para a gente fazer?" (11:32:20 GMT; link da página dos bots postado no morcegueta (msg 275, reply à 265, 14:54 GMT)). Status: aparentemente resolvido. Depende de: Main entrega.
- **Código do onsinhabot não localizado; token dedicado para o bot de palavra-chave** — literal: relatos da Main (13:36 GMT). Status: pendente. Depende de: ela passa código/token.
- **Ordem dos turnos 2 e 3 do organizador; "cancel/cancela" 61-65; listas de moda e geral; tabela de tipos de produto (desfazer mudanças da Main?)** — literal: pends antigos do doc (pends 11:54-12:34). Status: pendente. Depende de: Main/ela.
- **Como o bot de notificações avisa sem reação de bot** — literal: pend antigo (adm 111-133). Status: pendente. Depende de: Main.
