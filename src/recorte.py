"""Recorte de produto sobre a onca. REGRAS PERMANENTES (dela):
1. So o fundo CONECTADO A BORDA da foto sai. Rotulo, embalagem e qualquer parte
   branca DENTRO do produto fazem parte dele e ficam (buracos internos sao preenchidos).
2. Sem sombra/base branca embaixo; sem comida/acessorio que nao seja o produto.
3. Escala padrao: produto ocupa ~65% da moldura (1040 de 1600), com respiro.
4. Vidro/transparente: so o contorno externo; o interior fica como na foto, nunca recriar.
"""
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

def recortar_borda(caminho, limite=246):
    im = Image.open(caminho).convert("RGB")
    a = np.asarray(im).astype(int)
    branco = a.min(2) >= limite
    lab, _ = ndi.label(branco)
    borda = set(lab[0]) | set(lab[-1]) | set(lab[:, 0]) | set(lab[:, -1])
    borda.discard(0)
    fg = ~np.isin(lab, list(borda))
    fg = ndi.binary_opening(fg, iterations=2)
    lab, n = ndi.label(fg)
    tam = ndi.sum(fg, lab, range(1, n + 1))
    # mantem todos os componentes relevantes (ex.: caixa + frasco), descarta so ruido
    manter = [i + 1 for i, t in enumerate(tam) if t >= 0.04 * tam.max()]
    fg = ndi.binary_fill_holes(np.isin(lab, manter))
    ys, xs = np.where(fg)
    rgba = np.dstack([np.asarray(im), (fg * 255).astype("uint8")])
    return Image.fromarray(rgba).crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
