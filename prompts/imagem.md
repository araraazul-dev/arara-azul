# Prompt de imagem (regras dela, permanentes). Ler em TODO slot antes de gerar qualquer foto.

Fonte: conversas dela (Telegram, repassadas ao agente) e docs/regras_imagem_e_repost.md. Se uma regra nova chegar, acrescentar aqui e dar push.

## Origem da foto
1. A foto NAO precisa ser a do anuncio. Se a do anuncio for ruim (infografico, selo, badge, colagem, modelo/pessoa, cena/ambiente, texto em cima), buscar outra.
2. Busca fixa e sem custo: Google Imagens (navegador em nuvem, config-h) com marca + nome do produto + "fundo branco". Entre os resultados, escolher a foto LIMPA de produto de MAIOR RESOLUCAO (minimo 700px no menor lado). Nunca API paga.
3. Fotos do Mercado Livre nao servem. Preferir site da marca, packshot, varejista grande.
4. Conferir que a foto e do MESMO produto/modelo/cor do anuncio. Na duvida, descartar a foto.
5. Nunca usar: banner, colagem, selo/badge com texto, infografico, modelo/pessoa, cena, mosaico de varias variacoes.

## Corte e composicao
1. Remover SOMENTE o fundo externo. Produto inteiro sobre o fundo de onca (onca_bg), centrado, ocupando ~65% do canvas, sem cortes.
2. Nunca apagar parte do produto. "Produto apagado" e a pior reclamacao dela: partes brancas, rotulos, tampas, vidro/transparente, kits de varias pecas tem que ficar inteiros. Se o corte apagar peca, trocar de foto.
3. Vaos internos (alcas, lacos, furos) mostram a onca. Sem sombra, sem halo, sem branco estranho ao redor.
4. Vidro/transparente: recriar so no trecho (nunca branco).
5. Dar zoom nas bordas e nos rotulos antes de postar. Reprovou, refaz.
6. Banco de imagens: reutilizar recortes ja aprovados (data/banco_imagens).

## Correcao e repost
1. Foto errada = editMessageMedia no mesmo post (edm.sh mantem a legenda). NUNCA apagar e repostar por causa de foto.
2. Corrigir so o que ela apontar. Posts aprovados por ela nao se mexe.
3. Posts que ela apagou nao voltam.

## Acrescimos da revisao das conversas (05 a 07/12)
- Resolucao: a foto tem que ser de ALTA RESOLUCAO (galeria do anuncio ou Google Imagens, nunca miniatura esticada). Foto pequena = trocar. O revisor de imagem confere isso.
- Sombra: remover a sombra de contato e a base clara sob o produto. Nao manter sombra.
- Rotulo e embalagem BRANCOS fazem parte do produto e ficam (faixa branca de caixa, rotulo de frasco/perfume, tampa, lingueta, solado claro). O erro recorrente e apagar branco junto com o fundo branco.
- Vaos internos (alca, argola, grade, furo, cabo): mostram a onca atras (fundo de onca, nunca branco/bege/cinza). MAS partes que sao do produto nao podem virar buraco (interior de cafeteira, moedor, caixa).
- Pecas finas (alcas, cabos, fios, pernas, espatulas, ganchos, pontas de caneta): a mascara preserva. Sem erosao agressiva nem limiar que apague linha fina. Sem halo/franja clara na borda (decontaminar cor da borda).
- Vidro e transparente: nunca deixar so o fundo branco nem remover o vidro. Porta de vidro (ex air fryer): recriar SOMENTE o trecho do vidro e colar sobre o original, mantendo o resto. Potes/copos de vidro e cuba de plastico transparente: apagar o fundo so no contorno, manter o vidro inteiro e consistente (nada de metade apagada e metade suja). Se as duas regras divergirem, vale a mais recente dela (07/12: nao descartar item por causa do vidro, mas conferir em zoom).
- Escala/proporcao: produto ~65% do canvas, centralizado, sem esticar nem aumentar demais (garmin e fones grandes demais foi reclamacao). Produto pequeno ou deslocado tambem e erro.
- Fidelidade: a foto e do produto REAL e do modelo/cor/quantidade do anuncio. Proibido imagem gerada ou refeita por IA que mude o produto (porta-temperos 406). Excecao so se ela aprovar.
- Nunca deixar de postar so porque o recorte falhou: procurar outra foto (Google Imagens por texto com marca+modelo, tbs=isz:l, ou busca reversa/Lens pela foto do anuncio) antes de descartar. Ultimo recurso, so se nao achar nada: foto de ambiente (evitar ao maximo).
- Posts no horario vem antes de foto perfeita: postar no horario e corrigir a foto depois por edicao. Nenhuma foto ruim fica sem correcao.
- Checagem visual: olhar a imagem final de verdade (visao) e comparar lado a lado com o anuncio, em zoom nas bordas, rotulos, vaos e transparencias, antes de postar. Ao corrigir, baixar a foto realmente postada no Telegram (nao o arquivo local) e mandar zoom antes/depois quando ela pedir.
- Banco de imagens: toda imagem aprovada fica por produto (ASIN/link/titulo) em data/banco_imagens; produto repetido reusa a boa (creatina max titanium de ontem), sem refazer pior.
- Busca no Google (imagem e preco): navegador simulando humano (Selenium/navegador em nuvem, atrasos aleatorios, rolagem, digitacao), sem API paga.
- Reducao de risco: nunca remover rotulo; nao confiar em "revisei" sem olhar a imagem.
