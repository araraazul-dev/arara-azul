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
