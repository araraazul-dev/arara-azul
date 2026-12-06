#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Revisor de FOTO e TITULO (modulo separado do revisor de produto). Sem IA.
Uso: revisor_foto_titulo.py FOTO 'LEGENDA_HTML'   -> imprime OK ou REPROVADO + motivos (exit 0/3)"""
import re, sys
import numpy as np
from PIL import Image
from scipy import ndimage
MARCAS = "adidas nike puma fila mizuno asics olympikus electrolux brastemp consul philco mondial oster tramontina intelbras roku jbl samsung lg xiaomi apple growth dux integralmedica max titanium dark lab haskell elseve loreal l'oreal kadi churu golden premier pedigree natura eudora boticario invictus paco rabanne la roche-posay roche posay nivea dove neutrogena sandisk kemei hipercal".split()
def onca(px):
    r, g, b = [px[..., i].astype(int) for i in range(3)]
    return (r > 110) & (r < 225) & (g > 90) & (g < 195) & (b > 60) & (b < 175) & (r > b + 25)
def titulo(html):
    e = []
    L = [l for l in html.strip().split("\n")]
    if len(L) not in (3, 4) or any(not l.strip() for l in L): e.append("legenda deve ter 3 linhas coladas (4 se tiver linha de cupom), sem linha em branco")
    m = re.search(r'☆ ([^<]+)</a>', L[0] if L else "")
    if not m: return e + ["linha 1 sem ☆ titulo linkado"]
    t = m.group(1)
    if t != t.lower(): e.append("titulo nao esta em minusculas")
    if len("☆ " + t) > 30: e.append("titulo > 30 caracteres com ☆")
    tl = " " + t.lower() + " "
    for b in MARCAS:
        if " " + b + " " in tl or tl.strip().startswith(b + " "): e.append("marca no titulo (MANUAL 7): " + b); break
    if re.search(r"<s>[^<]*<a|<a[^>]*>[^<]*<s>", html): e.append("riscado nao pode ter link")
    if "🐆" not in (L[-1] if L else ""): e.append("ultima linha sem marketplace 🐆")
    return e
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
    ys, xs = np.where(big); y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
    if x0 <= 2 or y0 <= 2 or x1 >= W - 3 or y1 >= H - 3: e.append("produto encosta/corta na borda")
    cx, cy = (x0 + x1) / 2 / W, (y0 + y1) / 2 / H
    if abs(cx - .5) > .08 or abs(cy - .5) > .08: e.append("produto descentralizado (%.2f,%.2f)" % (cx, cy))
    esc = max(x1 - x0, y1 - y0) / W
    if esc < .5: e.append("produto pequeno demais (%.0f%% do quadro)" % (esc * 100))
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
