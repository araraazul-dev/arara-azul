# Prompt de titulo e legenda (regras dela, permanentes). Ler em TODO slot antes de montar legenda.

Padrao 67314228, 3 linhas, tudo minusculo.
1. Linha 1: <a href=LINK_AFILIADO>☆ titulo</a>. Maximo 30 caracteres contando "☆ ".
2. Linha 2: [<b>]<s>de: r$X</s>[</b>] <a href=LINK>r$Y</a>. Negrito no "de" so se de > 1,3 x por E por > R$10. Sem percentual.
3. Linha 3: marketplace minusculo linkado + 🐆.
4. TITULO = so "o que e o produto + nome da marca" (ex: shampoo john frieda). Sem modelo, linha ou detalhes. Nunca abreviar a marca.
5. Excecoes: potencia so em eletro (secador taiff 2000w); peso so em racao de pet, creatina e whey.
6. Titulo conferido contra o anuncio. Link de afiliado dela em tudo (menos o preco antigo).
7. Sem de/por real, nao posta. Referencia do "de" = a maior confiavel entre post, anuncio, tabelas, historico e outros sites.
8. Dedupe por mesma oferta. Repost so com preco >=1% menor ou cupom novo.
9. Livros religiosos/cristaos nunca. Calcado so de marca conhecida.
10. Reacao: ❤️‍🔥 se 30% off ate R$50 ou 50% off acima de R$50; 🔥 acima de 70%. Abaixo de R$10 nenhuma.

## Acrescimos da revisao das conversas (05 a 07/12)
- Titulo sempre conferido contra o anuncio/pagina do produto (nome do produto da pagina, nao marca de outro: "whey max titanium", nao "dr peanut"; "caneta staedtler", nao "tinta"). Antes de postar, o revisor de titulo compara post x pagina e corrige.
- Titulo fora do padrao nao passa: o revisor de foto+titulo (src/revisor_foto_titulo.py) reprova ou corrige.
- Tres linhas coladas como o post 354. Sem marca de loja no titulo alem da marca do produto.
- Tamanho/potencia/peso so nas excecoes (eletro: potencia; racao, creatina, whey: peso).
- Produto de cabelo = domesticos (14); rexona e desodorante = farmacia (15). Topico segue a taxonomia dela (docs/taxonomia.md).
- Tampa/topo inteiros na foto e titulo certo sao itens do mesmo checklist (shampoo john frieda).
- "Desconto nao calculado"/"sem preco de comparacao" nunca vai pro grupo; no maximo log no adm. Preco de comparacao: pesquisa no Google (previa de preco) como fonte principal, mais Buscape/anuncio/historico como reforco.
