# Especialistas por tópico: regras por categoria (proposta)

Regras gerais (valem para todos): só link de afiliada dela; sem link, não posta. Veredito só AUTO-POST ou REJEITADO. Título minúsculo, até 30 caracteres com a estrela, nome genérico do produto sem marca (MANUAL §7), 3 linhas coladas. Não repetir o mesmo produto/modelo (oferta diferente, sem prazo fixo (src/dedupe_oferta.py), olhando o histórico do grupo, inclusive posts dela e de outros robôs). Marca igual com modelo diferente pode. Não existe limite por marca. Foto nunca do anúncio, recorte sobre o fundo de onça, conferir zoom em bordas, rótulos e vãos. Vendedor de terceiro com poucas vendas ou sem comentários: rejeita. Preço do canal diferente da página não bloqueia. Condição (pix, cupom) vai na linha do preço.

## Mercado (tópico 10)
- Âncora do "de": Zaffari. Atacadão e atacarejos não servem de referência.
- Só marca conhecida, embalagem identificável, preço por unidade/kg compatível.
- Foto: Drogasil, site da marca ou varejista. Preço crônico descarta.

## Farmácia (15)
- La Roche-Posay e todo dermocosmético de farmácia (Vichy, Avène, Eucerin, Cetaphil, CeraVe, Isdin, Bioderma) vão para FARMÁCIA (15), não para cosméticos (24). Cosméticos/makes ficam só para perfume e maquiagem.
- Âncora: Panvel. Não divulga remédio. Só higiene, dermocosmético, vitamina de venda livre.
- Foto: Drogasil.

## Suplementos (15 no mapa atual)
- Só marca reconhecida (Dux, Max Titanium, Growth, Integralmedica etc.), vendedor oficial/MercadoLíder.
- Título com peso/sabor. Rejeita lote vencendo ou genérico sem marca.

## Perfumes e cosméticos (24) e makes (23)
- Perfume posta aqui. Boticário, Natura, Eudora, Siàge liberados.
- Em makes, âncora do "de" é preço cheio Sephora.
- Foto: cuidado com caixas (halo, branco estranho). Zoom no rótulo e na tampa.
- Só vendedor oficial; rejeita decant e falsificável sem comentários.

## Domésticos (14) e bazar (131)
- Marca identificável (Tramontina, Electrolux, Mondial, Oster...). Rejeita item sem marca.
- Foto com alças e vãos: o fundo de onça tem que aparecer por dentro.

## Eletrônicos (20)
- Marca e modelo no título. Vendedor oficial ou MercadoLíder com muitas avaliações.
- Rejeita recondicionado sem aviso, importado sem garantia, "de" inflado fora do mercado.

## Esportes (30) e camping (18)
- Âncora: loja oficial da marca ou Decathlon. Tênis ML entra só se a regra "roupa ML não posta" for lida como exceção (hoje: não).
- Foto: Decathlon vtex ou site da marca.

## Pets (17)
- Ração e acessórios de marca (Golden, Premier, Pedigree, Churu). Peso no título.

## Calçados (13) e moda (16)
- Roupa do ML não posta. Roupa só da Shein. Calçado de marca com foto limpa da variante certa; sem a variante certa, rejeita.

## Carros (19), eletrônicos de carro
- Marca conhecida, compatibilidade no título; rejeita genérico.

## Prioridade de marketplace
1º maior comissão; empate: ML, Amazon, Magalu (frete). Amazon: link /dp/ASIN?tag=maitww065-20; se não der para conferir vendedor, posta mesmo assim. Magalu: magazinevoce.com.br/onsapintada.

## Regra permanente (dela)
- NUNCA repostar um anúncio por causa da foto. Foto errada se corrige editando a imagem no mesmo post.

## Regras explícitas dela (vencem a taxonomia)
- Whey, creatina e suplemento esportivo = ESPORTES 30 (67237541). Vitaminas, minerais e nutrição funcional = farmácia 15.
- Cabelos (shampoo, condicionador, leave-in) = farmácia 15, exceto ELSEVE: daqui pra frente vai para MERCADO 10 (67238986).
- La Roche-Posay e dermocosméticos = farmácia 15.
- Fonte oficial das categorias por tópico: docs/taxonomia.md (lista dela).

## Lista fechada: cabelo/higiene de supermercado (MERCADO 10)
- Shampoo, condicionador, máscara capilar, leave-in e creme de pentear: marca na lista = MERCADO 10: dove, elseve, pantene, seda, clearmen, head & shoulders, tresemmé.
- Marca fora da lista = FARMÁCIA 15 (ex.: shiseido, kérastase, mise en scène, fino, kerasys, tsubaki, wella, haskell).
- Lista em data/marcas_mercado_cabelo.json. Não existe limite de 1 post por marca por dia.

## Lista fechada: cabelo/higiene de supermercado (MERCADO 10) - ESCOPO
- A lista fechada (dove, elseve, pantene, seda, clearmen, head & shoulders, tresemmé) SÓ vale para shampoo, condicionador e máscara capilar.
- Leave-in, creme de pentear e qualquer outro produto dessas marcas = FARMÁCIA 15 sempre.
- Rexona e Nivea são farmácia (desodorante/creme); não entram na lista de mercado. Sem lista "e cia": só as 7 marcas acima.

## Duplicados Mercado x Farmácia RESOLVIDO (67263821)
- Os 20 itens duplicados vão TODOS pro MERCADO 10: sabonetes (barra/líquidos), máscaras capilares, cremes p/ pentear, desodorantes, antitranspirantes, higiene bucal completa, papel higiênico, lenços (papel/umedecidos), algodão, cotonetes, absorventes, protetores diários, barbear (aparelhos/espumas), protetores solares.
- Consequência: rexona/desodorante e protetor solar = MERCADO 10.
- Prioridade: regra de marca de cabelo continua valendo para shampoo/condicionador/máscara COM marca (lista fechada). Sem marca, vale a taxonomia.
- PENDENTE nela: máscara capilar de marca FORA da lista (ex.: wella) - revisor manda farmácia 15 (regra de marca é mais específica), mas a taxonomia nova manda mercado. Creme de pentear/leave-in de marca da lista fica farmácia (67258255). Sem mover posts.

## Pets/Camping/Viagens: itens são ESPECÍFICOS do tópico (67266683)
- Nome repetido em pets/camping/viagens NÃO é conflito: shampoo ≠ shampoo p/ cachorro, almofada ≠ almofada p/ cachorro.
- O revisor só manda pra esses tópicos quando o título tem contexto (pet, cachorro, gato, camping, viagem...) ou o item é específico por natureza (ração, coleira, saco de dormir, barraca).

## Taxonomia simplificada (67261701)
- Variações específicas colapsadas no genérico dentro de cada subcategoria (óleo de soja/canola/coco -> óleo). Categorias mantidas.
- Original preservado em data/taxonomia_original.json e docs/taxonomia_original.md.
