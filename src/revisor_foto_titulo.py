#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Revisor de FOTO e TITULO (modulo separado do revisor de produto). Sem IA.
Uso: revisor_foto_titulo.py FOTO 'LEGENDA_HTML'   -> imprime OK ou REPROVADO + motivos (exit 0/3)"""
import re, sys

# prompts de imagem/titulo versionados no repo (lidos a cada execucao; ver prompts/*.md)
def carregar_prompts():
    import os
    base = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "prompts")
    out = {}
    for n in ("imagem", "titulo"):
        try:
            out[n] = open(os.path.join(base, n + ".md"), encoding="utf-8").read()
        except OSError:
            out[n] = ""
    return out
PROMPTS = carregar_prompts()
import numpy as np
from PIL import Image
from scipy import ndimage
MARCAS = "adidas nike puma fila mizuno asics olympikus electrolux brastemp consul philco mondial oster tramontina intelbras roku jbl samsung lg xiaomi apple growth dux integralmedica max titanium dark lab haskell elseve loreal l'oreal kadi churu golden premier pedigree natura eudora boticario invictus paco rabanne la roche-posay roche posay nivea dove neutrogena sandisk kemei hipercal".split()
def onca(px):
    r, g, b = [px[..., i].astype(int) for i in range(3)]
    return (r > 110) & (r < 225) & (g > 90) & (g < 195) & (b > 60) & (b < 175) & (r > b + 25)
def titulo(html):
    """Padrao definitivo dela (67314228): tudo minusculo; titulo 1 linha COM marca quando fizer parte;
    link em todos os caracteres exceto o preco antigo; antigo sempre tachado "de: r$X", em negrito
    quando de > 1,3*por e por > 10; sem percentual; marketplace minusculo linkado."""
    e = []
    L = [l for l in html.strip().split("\n")]
    if len(L) != 3 or any(not l.strip() for l in L): e.append("legenda deve ter 3 linhas coladas, sem linha em branco")
    if not L: return e
    m = re.search(r'^<a href="[^"]+">☆ ([^<]+)</a>$', L[0])
    if not m: return e + ["linha 1 deve ser <a href=L>☆ titulo</a> inteiro linkado"]
    t = m.group(1)
    if t != t.lower(): e.append("titulo nao esta em minusculas")
    if len("☆ " + t) > 30: e.append("titulo > 30 caracteres com ☆")
    e += regra_titulo(t)
    txt = re.sub(r"<[^>]+>", "", html)
    if txt != txt.lower(): e.append("caracteres fora do link em maiusculo")
    if re.search(r"\(-?\d+%\)", txt): e.append("sem percentual no padrao novo")
    m2 = re.search(r'^(?:<b>)?<s>de: r\$([\d.,]+)</s>(?:</b>)? <a href="[^"]+">r\$([\d.,]+)([^<]*)</a>$', L[1])
    if not m2:
        e.append("linha 2 deve ser: [<b>]<s>de: r$X</s>[</b>] <a>r$Y (nota)</a> - antigo tachado e SEM link")
    else:
        de = float(m2.group(1).replace(".", "").replace(",", "."))
        por = float(m2.group(2).replace(".", "").replace(",", "."))
        negrito = L[1].startswith("<b><s>")
        if de > 1.3 * por and por > 10 and not negrito: e.append("de: r$ devia estar em NEGRITO (antes >30% acima e preco > r$10)")
        if not (de > 1.3 * por and por > 10) and negrito: e.append("negrito indevido no de: r$ (regra 7)")
    m3 = re.search(r'^<a href="[^"]+">[^<]+</a>$', L[2])
    if not m3: e.append("linha 3 deve ser o marketplace inteiro linkado")
    elif re.sub(r"<[^>]+>", "", L[2]) != re.sub(r"<[^>]+>", "", L[2]).lower(): e.append("marketplace em minusculo")
    return e

ELETRO = r"air ?fryer|secador|chapinha|ventilador|batedeira|omeleteira|liquidificador|aspirador|ferro|cafeteira|torradeira|sanduicheira|fritadeira|purificador|grill|processador|mixer|microondas|forno|lavadora|prancha|escova|modelador|aquecedor|panela el[eé]trica|moedor|chaleira|climatizador"
def regra_titulo(t):
    """Regra dela (69805558/69808013/69808431): [o que e] + marca; peso SO em racao; potencia SO em eletro."""
    e = []; tl = t.lower()
    if re.search(r"\b\d+[.,]?\d*\s?(kg|g|mg|ml|l|un|cm)\b", tl) and "ração" not in tl and "racao" not in tl:
        e.append("titulo com peso/volume/medida (so racao leva peso)")
    if re.search(r"\b\d+\s?w\b", tl) and not re.search(ELETRO, tl):
        e.append("titulo com potencia fora de eletro")
    return e
def corrige_titulo(t):
    """Correcao deterministica: tira peso/volume (fora de racao) e watts (fora de eletro)."""
    tl = t
    if "ração" not in tl.lower() and "racao" not in tl.lower():
        tl = re.sub(r"\s+\d+[.,]?\d*\s?(kg|g|mg|ml|l|un|cm)\b", "", tl, flags=re.I)
    if not re.search(ELETRO, tl.lower()):
        tl = re.sub(r"\s+\d+\s?w\b", "", tl, flags=re.I)
    return tl.strip()
def legenda(t, de, por, link, mkt, nota=""):
    """Monta a legenda no padrao definitivo. de/por: strings '949,00'."""
    d = float(de.replace(".", "").replace(",", ".")); p = float(por.replace(".", "").replace(",", "."))
    old = "de: r$%s" % de
    old = "<b><s>%s</s></b>" % old if (d > 1.3 * p and p > 10) else "<s>%s</s>" % old
    return '<a href="%s">☆ %s</a>\n%s <a href="%s">r$%s%s</a>\n<a href="%s">%s</a>' % (link, t, old, link, por, nota, link, mkt)
def foto(path, zoomdir=None):
    e = []
    im = Image.open(path).convert("RGB"); a = np.asarray(im); H, W, _ = a.shape
    if abs(H - W) > 0.15 * W: e.append("imagem nao e quadrada")
    bg = np.asarray(Image.open(__import__("os").environ.get("ONCA_BG", "/downloads/state/onca_bg.png")).convert("RGB").resize((W, H))).astype(int)
    prod = np.abs(a.astype(int) - bg).sum(axis=2) > 60
    prod = ndimage.binary_opening(prod, iterations=2)
    lab, n = ndimage.label(prod)
    if n == 0: return ["nenhum produto detectado"]
    sizes = ndimage.sum(prod, lab, range(1, n + 1)); big = lab == (1 + int(np.argmax(sizes)))
    # caixa do produto = uniao dos componentes relevantes (>=3% do maior), nao so o maior (kit, mangueira, acessorios soltos)
    keep = np.isin(lab, [i + 1 for i, sz in enumerate(sizes) if sz >= 0.03 * sizes.max()])
    ys, xs = np.where(keep); y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
    if x0 <= 2 or y0 <= 2 or x1 >= W - 3 or y1 >= H - 3: e.append("produto encosta/corta na borda")
    cx, cy = (x0 + x1) / 2 / W, (y0 + y1) / 2 / H
    if abs(cx - .5) > .16 or abs(cy - .5) > .16: e.append("produto descentralizado (%.2f,%.2f)" % (cx, cy))
    esc = max(x1 - x0, y1 - y0) / W
    if esc < .30: e.append("produto pequeno demais (%.0f%% do quadro)" % (esc * 100))
    if esc > .93: e.append("produto grande demais (%.0f%%)" % (esc * 100))
    ring = ndimage.binary_dilation(big, iterations=4) & ~ndimage.binary_dilation(big, iterations=1) & ~big
    lum = a.mean(axis=2); sp = a.max(axis=2).astype(int) - a.min(axis=2)
    halo = ring & (lum > 225) & (sp < 25)
    fr = halo.sum() / max(ring.sum(), 1)
    if fr > .5: e.append("halo branco ao redor do recorte (%.0f%% do contorno)" % (fr * 100))
    # buracos brancos internos (vaos que deveriam mostrar a onca)
    filled = ndimage.binary_fill_holes(big)
    inner = filled & ~big
    hl, hn = ndimage.label(inner)
    for i in range(1, hn + 1):
        c = hl == i
        if c.sum() > 300 and (np.abs(a.astype(int)[c] - bg[c]).sum(axis=1) > 40).mean() > .8: e.append("vao interno branco em vez de onca (%d px)" % c.sum()); break
    e += resolucao(a, big)
    e += brancos(a, big, bg, zoomdir)
    # recorte(a, big, bg) fica DESLIGADO (experimental, gera falso alarme)
    return e
def resolucao(a, big):
    """Foto em ALTA RESOLUCAO: dimensao minima + nitidez do produto (pega foto miuda ampliada)."""
    e = []; H, W = a.shape[:2]
    if max(H, W) < 700: e.append("foto em baixa resolucao (%dx%d; minimo 700px no lado maior)" % (W, H))
    g = np.asarray(Image.fromarray(a).convert("L"), dtype=float)
    gy, gx = np.gradient(g)
    sharp = float((gx ** 2 + gy ** 2)[big].mean())
    if sharp < 25: e.append("foto borrada/baixa resolucao (nitidez %.0f, minimo 25)" % sharp)
    return e
def brancos(a, big, bg, zoomdir=None):
    """Recorte apagou/segurou algo: regioes brancas do produto coladas no fundo.
    Tampa/rotulo branco = produto de um lado so (OK). Alcanca/contorno branco = produto
    dos DOIS lados opostos e fundo alem (erro de recorte: devia mostrar a onca).
    Salva zoom 2.5x de toda regiao branca grande para conferencia humana."""
    e = []
    br = big & (a.min(axis=2) > 232) & ((a.max(axis=2).astype(int) - a.min(axis=2)) < 28)
    lab, n = ndimage.label(br)
    z = 0
    for i in range(1, n + 1):
        c = lab == i
        if c.sum() < 500: continue
        z += 1
        ys, xs = np.where(c)
        y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
        ring = ndimage.binary_dilation(c, iterations=3) & ~c
        ry, rx = np.where(ring)
        if not len(ry): continue
        cy, cx = (y0 + y1) / 2, (x0 + x1) / 2
        dy, dx = ry - cy, rx - cx
        lado = np.where(np.abs(dx) > np.abs(dy), np.where(dx > 0, "L", "O"), np.where(dy > 0, "S", "N"))
        eh_prod = big[ry, rx]
        eh_bg = (np.abs(a.astype(int)[ry, rx] - bg[ry, rx]).sum(axis=1) <= 60)
        pl, bl = set(lado[eh_prod]), set(lado[eh_bg])
        opostos = ({"L", "O"} <= pl) or ({"N", "S"} <= pl)
        if zoomdir:
            import os
            py0, py1 = max(y0 - 40, 0), min(y1 + 40, a.shape[0]); px0, px1 = max(x0 - 40, 0), min(x1 + 40, a.shape[1])
            Image.fromarray(a[py0:py1, px0:px1]).resize(((px1 - px0) * 5 // 2, (py1 - py0) * 5 // 2), Image.LANCZOS).save(os.path.join(zoomdir, "branco_%d.jpg" % z), quality=92)
        if opostos and bl:
            e.append("regiao branca entre produto e fundo (alca/contorno apagado ou fundo nao recortado; %d px em y%d-%d x%d-%d) - dar zoom: devia ser produto ou onca, nao branco" % (c.sum(), y0, y1, x0, x1))
    return e
if __name__ == "__main__":
    import os
    zd = None
    args = [x for x in sys.argv[1:] if not x.startswith("--zoomdir=")]
    for x in sys.argv[1:]:
        if x.startswith("--zoomdir="):
            zd = x.split("=", 1)[1]; os.makedirs(zd, exist_ok=True)
    e = foto(args[0], zd) + (titulo(args[1]) if len(args) > 1 else [])
    print("OK" if not e else "REPROVADO: " + "; ".join(e)); sys.exit(0 if not e else 3)

def recorte(a, big, bg):
    """DEFEITOS DE RECORTE (pixels): (1) branco chapado dentro de vaos/alcas/entre pecas (devia mostrar a onca);
    (2) branco/cinza claro colado no contorno externo (halo, sombra, base branca, painel); (3) sombra clara sob a base.
    Branco 'de verdade' do produto tem gradiente; preenchimento de recorte e liso e quase 255."""
    e = []; ai = a.astype(int)
    mn = ai.min(axis=2); sp = ai.max(axis=2) - mn
    liso = ndimage.uniform_filter(mn.astype(float), 5)
    lisos2 = ndimage.uniform_filter(mn.astype(float) ** 2, 5) - liso ** 2
    plano = lisos2 < 6
    # (1) vaos: area lisa e clara dentro do fecho convexo grosseiro do produto
    claro = big & (mn >= 222) & (sp <= 22) & plano
    cl, cn = ndimage.label(claro)
    fora = ~ndimage.binary_dilation(big, iterations=1)
    nvao = 0
    for i in range(1, cn + 1):
        c = cl == i; n = int(c.sum())
        if n < 250: continue
        borda = ndimage.binary_dilation(c, iterations=3) & ~c
        pbg = (borda & fora).sum() / max(borda.sum(), 1)
        # tocando o fundo (halo/painel) ou cercado por produto escuro (vao preenchido)
        ring = ndimage.binary_dilation(c, iterations=6) & ~ndimage.binary_dilation(c, iterations=2) & big
        escuro = (ai[ring].mean(axis=1) < 170).mean() if ring.sum() else 0
        if pbg > .12 and n > 600: nvao += 1; ys, xs = np.where(c); ult = (xs.min(), ys.min(), xs.max(), ys.max())
        elif escuro > .6 and n > 250: nvao += 1; ys, xs = np.where(c); ult = (xs.min(), ys.min(), xs.max(), ys.max())
    if nvao: e.append("recorte ruim: %d area(s) de branco/cinza chapado em vao, alca, entre pecas ou colado no contorno (ultima em x%d-%d y%d-%d); devia mostrar a onca" % (nvao, ult[0], ult[2], ult[1], ult[3]))
    # (2) halo claro no contorno externo
    ring = ndimage.binary_dilation(big, iterations=7) & ~ndimage.binary_dilation(big, iterations=1) & ~big
    pal = ring & (mn >= 200) & (sp <= 30) & ((np.abs(ai - bg).sum(axis=2)) > 60)
    fr = pal.sum() / max(ring.sum(), 1)
    if fr > .25: e.append("halo/sombra clara ao redor do produto (%d%% do contorno)" % (fr * 100))
    return e
