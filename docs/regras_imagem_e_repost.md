# Regras de imagem e repost (da operadora, permanentes)

## Checagem de imagem (antes de postar)
- Produto inteiro, centrado, boa escala, sem cortes, sem halo nem branco estranho.
- Manter partes brancas, rótulos e tampas do produto.
- Vãos internos (alças, laços) têm que mostrar o fundo de onça.
- Dar zoom nas bordas e nos rótulos antes de postar.
- Foto nunca vem do anúncio do Mercado Livre: site da marca ou varejista, recortada sobre o fundo de onça.
- Automático: src/revisor_foto_titulo.py (etapa própria, antes de postar). Reprovou, refaz.

## Nunca repostar por causa da foto
- Foto errada se corrige editando a imagem no mesmo post (editMessageMedia). Nunca apagar e repostar.

## Duplicado
- Não repetir o mesmo produto/modelo (oferta diferente, sem prazo fixo (src/dedupe_oferta.py), olhando o histórico do grupo). Marca igual com modelo diferente pode. Não existe limite por marca.
