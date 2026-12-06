# Especificação e regras de cada bot (arara-azul)

Atualizado em 06/12/2026. Repo: https://github.com/araraazul-dev/arara-azul (público, minutos de Actions ilimitados).
Nota de numeração: aqui os bots são numerados como no seu pedido (1 Zaffari, 2 Panvel, 3 Sephora, 4 especialista mercado, 5 especialista farmácia). No arquivo bots/SPEC.md os especialistas ainda aparecem como "bot 3" e "bot 4".

## Regras gerais (valem para todos)

1. **100% grátis** (regra 67395390): só GitHub Actions ou Render free. Sem proxy, API ou servidor pago. Se um site bloquear, acho solução grátis ou digo que não existe.
2. **Autonomia** (67356724): cada bot roda sozinho a partir do repo, sem agente nem wake. Os wakes atuais ficam só como contingência.
3. **Identidade** (67357321, 67547759, 67548782): as automações do GitHub (tabelas e avisos de erro no adm) usam **@curadoriapromosonsabot**. Os POSTS de promoção no grupo, as reações (❤️‍🔥, 🔥) e os comandos saem pelo bot público **@onsinhabot** ("oncinha pintada"), como hoje. Nenhuma automação usa o bot Instinct (o chat dela com a Main).
4. **Aviso de erro no adm** (67404861): em qualquer erro (bloqueio, 429, menos produtos que o mínimo, falha do run) o bot POSTA no grupo adm (-5387656596) uma mensagem curta: qual bot, qual erro, que horas. Nada de falha silenciosa. No workflow isso é um passo `if: failure()`.
5. **Tabelas**: bots 1, 2 e 3 enviam a tabela no adm entre 4h e 5h BRT, em horário aleatório. Bots 4 e 5 leem a tabela do grupo adm às 5h (67335844).
6. **Última tabela** (67405795): os especialistas usam a ÚLTIMA tabela enviada no adm para cada loja e dizem a data dela se a do dia falhou.
7. **Sem percentual**: o % não aparece no post, em nenhum lugar da legenda (67451043). Também é removido do texto de resumo que o revisor posta.
8. **Link**: todo link é afiliado seu. Se não der para gerar, o item não é postado.
9. **Veredito** do revisor: só AUTO-POST ou REJEITADO.
10. **Sem repetição**: mesmo produto/modelo a mesma OFERTA (produto + preço + cupom) não repete, sem prazo fixo; reposta só com preço menor (queda de 1% ou mais) ou cupom novo (src/dedupe_oferta.py) (histórico todo do grupo, incluindo seus posts).
11. Mercado Livre: acessar só as páginas necessárias, sem raspagem em massa.

## Padrão da legenda (os 8 pontos, 67314228)

1. Tudo em minúsculo.
2. Título em UMA linha.
3. Hiperlink em todos os caracteres, exceto o preço antigo.
4. Preço antigo riscado ("de: r$X"), usando o MAIOR entre o "antes" do marketplace e o preço cheio de Zaffari/Panvel/Sephora.
5. Sem duplicados.
6. Título diz o que é o produto, COM a marca quando ela faz parte do nome.
7. "de: r$" em NEGRITO quando o antes é mais de 30% acima do preço e o produto custa mais de R$10.
8. "antes" sempre riscado.

Formato final (3 linhas coladas):
```
☆ título com marca            (tudo linkado)
de: r$X (riscado, negrito se >30%)   r$preço (linkado)
marketplace em minúsculo 🐆     (linkado)
```

## Taxonomia e marcas de mercado

- Tópicos: mercado 10, calçados 13, domésticos 14, farmácia 15, moda 16, pets 17, camping 18, carros 19, eletrônicos 20, viagens 21, unhas 22, makes 23, cosméticos 24, esotéricos 25, hobbies 26, serviços 27, livros 28, acessórios 29, esportes 30, bazar 131, jardinagem 35, grow 36.
- Cabelo: lista fechada de marcas (dove, elseve, pantene, seda, clearmen, head & shoulders, tresemmé) vale SÓ para shampoo, condicionador e máscara, que vão para mercado 10. Leave-in, creme de pentear e outros dessas marcas vão para farmácia 15.
- 20 itens duplicados entre Mercado e Farmácia foram para MERCADO 10 (67263821). Rexona, desodorante e protetor solar = mercado.
- Whey e creatina = esportes 30. Perfume = cosméticos 24. Pets, camping e viagens têm itens próprios do tópico.
- Só o especialista de mercado (bot 4) acessa data/taxonomia.json. Os bots de tabela (1, 2, 3) não acessam.

---

## Bot 1: Zaffari (tabela diária)

- **Função:** catálogo completo do Zaffari com produto | marca | preço cheio (sempre o ListPrice, nunca o preço promocional).
- **Entrada:** API pública VTEX do Zaffari, paginando por caminho de categoria (295 categorias folha).
- **Saída:** documento .txt + resumo mutado no adm; JSON/TXT commitados em bots/zaffari/ (usados pelo revisor e pelos especialistas).
- **Horário:** cron 04:03 BRT mais espera aleatória de 0 a 55 min (workflow .github/workflows/zaffari.yml). Roda sozinho no Actions.
- **Proteções:** 6s entre requisições, espera crescente em 429 (até 5 min), página com erro 500 persistente é pulada. Aborta com alerta se vier menos de 500 produtos.
- **Aviso de erro:** passo `if: failure()` posta no adm via @curadoriapromosonsabot (testado).
- **Pendente:** o primeiro run completo ainda não terminou. O primeiro teste foi interrompido por 429 após 554 produtos; ajustei o ritmo e disparei de novo, resultado em checagem. Falta confirmar total de produtos e prova de cobertura.

## Bot 2: Panvel (outro agente; dados do README)

- **Função:** tabela do que a Panvel vende e entrega ela mesma (filtro sellers=Panvel), preço cheio (originalPrice). Sem remédios nem Panvel Clinic (regra sua, 06/12).
- **Entrada:** API interna panvel.com via curl_cffi imitando o TLS do Chrome (o bloqueio Akamai é por impressão digital TLS, não por IP).
- **Saída:** CSV + resumo no adm; bots/panvel/data/tabela_panvel.json e .csv no repo.
- **Cobertura medida em 06/12:** 22.137 itens brutos, 10.605 produtos únicos, 69 grupos, cerca de 6 min.
- **Horário:** 07:00 UTC (4h BRT) com espera aleatória de 0 a 55 min.
- **Segurança:** confere via getMe que o bot é o @curadoriapromosonsabot e via getChat que o grupo é o adm; se divergir, aborta sem postar.
- **Pendente:** passo `if: failure()` de aviso de erro (modelo: zaffari.yml); resultado do run de teste com enviar=false.

## Bot 3: Sephora (outro agente; dados do cabeçalho do código)

- **Função:** catálogo completo da Sephora Brasil, preço cheio (product-standard-price, senão o preço único; nunca o promocional).
- **Entrada:** HTML das páginas de categoria e marca (Salesforce Commerce Cloud), via HTTP simples, 8 conexões e 0,4s de pausa, espera em 429/5xx. Dedupe pelo id do produto.
- **Saída:** .txt no adm (mutado) e bots/sephora/tabela_sephora.json/.txt no repo. Prova de cobertura: ids da tabela contra o sitemap de produtos.
- **Horário:** 06:50 UTC (03:50 BRT) mais espera aleatória de 0 a 25 min e varredura de 20 a 30 min. Workflow .github/workflows/bot_sephora.yml.
- **Estado:** workflow movido, secret CURADORIA_BOT_TOKEN criado, teste disparado. Resultado ainda não lido.
- **Pendente:** confirmar o teste e o aviso de erro no adm; o caminho da tabela deve ser bots/sephora/data/tabela_sephora.json para o revisor encontrar (hoje o código grava em bots/sephora/tabela_sephora.json, a alinhar).

## Bot 4: Especialista em mercado

- **Função:** comparar a tabela Zaffari com Mercado Livre, Amazon, Magalu e Shopee e achar ofertas. É o único com acesso à taxonomia.
- **Entrada:** a ÚLTIMA tabela Zaffari enviada no adm (lida do grupo, às 5h).
- **Saída:** candidatos a post, que passam pelos revisores.
- **Pendente:** NÃO codificado. O esquema de casamento (produto/marca/gramatura) precisa da sua aprovação antes. Proposta a enviar: marca igual, todas as palavras do nome de referência no produto, mesma gramatura/quantidade com unidades normalizadas, e descarte se duas referências divergirem mais de 25%.

## Bot 5: Especialista em farmácia

- **Função:** igual ao bot 4, com a tabela Panvel (e Sephora para cosméticos, a definir). Tópico farmácia 15 e afins.
- **Entrada:** última tabela Panvel no adm, às 5h.
- **Pendente:** não codificado; depende do esquema do bot 4 aprovado.

## Revisor de produto (src/curadoria.py)

- **Função:** verificar vendedor oficial/MercadoLíder, avaliações, preço ao vivo abaixo do "de", falsificação por comentários, e calcular o desconto.
- **Entrada:** posts dos 6 canais (urubupromo, gatunopromos, ClubeKotas, lobaopromo, pobres, promonocontext).
- **Saída:** AUTO-POST ou REJEITADO com motivo curto (sem %).
- **Regra do crônico (ordem 67442137):** quando o post não traz de/por legível (antes dava "desconto não calculado"), o revisor usa o valor anunciado e compara com o preço CRÔNICO (cheio de Zaffari/Panvel/Sephora; o mais alto confiável). O "de:" é montado a partir do crônico. Sem crônico confiável, descarta. Código em src/cronico.py. Casamento conservador (marca, palavras, gramatura, divergência máxima de 25%).
- **Pendente:** a tabela Zaffari completa e a da Sephora ainda não estão no repo, então hoje só farmácia/Panvel ganha crônico. Não há histórico de marketplace como fonte. Falta testar com casos reais antigos dos logs.

## Revisor de foto e título (src/revisor_foto_titulo.py)

- **Função:** conferir se a legenda segue os 8 pontos e se a foto está boa.
- **Foto:** produto inteiro, centrado, sem cortes nem halo, recorte sem apagar ou embranquecer partes (zoom nas áreas brancas), resolução mínima 700 px, imagem quadrada, fundo de onça.
- **Regra permanente:** nunca repostar por causa de foto; corrigir editando a imagem no mesmo post. Mover post só com pedido seu (copiar e apagar).
- **Pendente:** nada aberto de código; as correções de legenda já foram aplicadas por edição nos posts.

## Revisor de tópico (src/revisor_topico.py)

- **Função:** colocar cada post no tópico certo pela taxonomia.
- **Regras:** as da seção Taxonomia acima. A taxonomia (simplificada, aprovada por ela) é REFERÊNCIA, não regra (67555723, 67556277): item sem match vai para a categoria mais parecida (pistas em data/taxonomia_pistas.json, depois sobreposição de palavras), sem pedir a ela. Duplicatas entre tópicos: decididas por ela pelo TIPO/USO (bicho = Pets, gente = tópico da pessoa), tabela em data/duplicatas_decisao.json; o que não está na tabela segue a mesma regra de contexto (pet, unha, maquiagem, camping, carro).
- **Pendente (aguardam sua decisão):**
  1. Máscara capilar de marca fora da lista (wella, kérastase): regra de marca manda farmácia, taxonomia nova manda mercado. Hoje o revisor aplica farmácia.
  2. Sem tópico: agora resolvido por similaridade (purificador e panela elétrica = Domésticos).
  3. Duplicatas entre outros tópicos (caixas de som em domésticos e eletrônicos; lanternas em 6 tópicos).
  4. Taxonomia simplificada aguardando sua revisão.
  5. Post de lençol não localizado; Roku (389) sumiu, repostar?

## Notificações e reações

- **Reações:** ❤️‍🔥 quando o desconto passa de 30% e o preço de R$10; 🔥 na hora quando passa de 70%; 🔥 no maior desconto absoluto em R$ de cada período, às 12h, 18h e 23:59 BRT.
- **Status:** a cada 10 min, lista dos 9 bots no adm via @nspntdaibot (riscado = feito, negrito = fazendo), só andamento de código.
- **Pendente:** nada de código; as reações dos períodos rodam por wake (contingência), ainda sem versão autônoma no Actions.

## Postador

- **Função:** publicar no grupo "promoções da onsinha" (-1005612336690), no tópico certo, com a foto recortada sobre onca_bg, legenda no padrão, mutado, com dedupe e reação.
- **Entrada:** itens aprovados pelos revisores, com link afiliado seu (ML pelo botão Compartilhar, Amazon com tag maitww065-20, Shopee pelo script próprio).
- **Bot:** posta pelo @onsinhabot (confirmado por ela, 67548782). Não há troca de bot.
- **Pendente:** hoje roda como varredura por agente a cada 5 min. Falta a versão autônoma no repo (sem agente). O bot antigo do Render segue intacto; o novo bot do GitHub segue PAUSADO. Rotinas de WhatsApp nunca foram iniciadas.
- **Depois que tudo fechar:** reconstruir o revisor "do zero" (67260778).
