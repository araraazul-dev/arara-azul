#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Revisor: confere cada achado antes de postar. Sem IA, so regras do MANUAL.
Uso: revisor.py achado.json  (ou importar revisar())
Veredito: AUTO-POST, AUTO-POST-RESSALVA (⚖️) ou REJEITADO + motivo."""
import json, re, sys, unicodedata
AFIL = [r"^https://meli\.la/\w+$", r"^https://s\.shopee\.com\.br/\w+$",
        r"^https://www\.amazon\.com\.br/dp/[A-Z0-9]{10}\?tag=maitww065-20$",
        r"^https://www\.magazinevoce\.com\.br/onsapintada/"]
GENERICAS = ("generico", "sem marca", "replica", "paralelo", "similar")
def norm(s): return unicodedata.normalize("NFD", s.lower()).encode("ascii", "ignore").decode()
def tokens(t):
    stop = {"de","da","do","para","com","kit","e","a","o"}
    return {w for w in re.findall(r"[a-z0-9]+", norm(t)) if w not in stop}
def r1_duplicado(a, hoje):
    """Reprova se o MESMO produto/modelo ja foi postado (hoje ou antes). Mesma marca com outro modelo pode.
    hoje = lista de titulos ja postados (csvs) + ids ML (MLB...) do posted.json."""
    pid = a.get("produto_id")
    tk = tokens(a.get("titulo", ""))
    for t in hoje:
        if pid and pid == t: return "duplicado: mesmo produto (%s) ja postado" % pid
        k = tokens(t)
        if tk and k and tk == k: return "duplicado: mesmo produto/modelo ja postado"
        modelo = {w for w in tk if re.search(r"\d", w) and re.search(r"[a-z]", w)}
        if modelo and modelo <= k and len(tk & k) >= 2: return "duplicado: mesmo modelo (%s)" % ",".join(sorted(modelo))
def r2_link(a):
    l = a.get("link", "")
    if not any(re.match(p, l) for p in AFIL): return "link nao e afiliado dela"
def r3_produto(a):
    if not a.get("marca"): return "sem marca clara"
    t = norm(a.get("titulo", ""))
    if any(g in t for g in GENERICAS): return "produto generico/replica"
    if a.get("marketplace") == "ml" and a.get("categoria") == "roupa": return "roupa do ML nao posta"
def r4_vendedor(a):
    v = a.get("vendedor", {})
    if v.get("oficial"): return None
    if not v.get("avaliacoes"): return "vendedor sem avaliacoes para validar"
    if v.get("vendas", 0) < 100: return "terceiro com poucas vendas"
    return "RESSALVA"
def revisar(a, hoje):
    motivos = []
    for f in (lambda: r1_duplicado(a, hoje), lambda: r2_link(a), lambda: r3_produto(a), lambda: r4_vendedor(a)):
        m = f()
        if m == "RESSALVA": ress = True; continue
        if m: motivos.append(m)
    if motivos: return {"veredito": "REJEITADO", "motivos": motivos}
    ress = a.get("vendedor", {}).get("oficial") is not True
    return {"veredito": "AUTO-POST-RESSALVA" if ress else "AUTO-POST", "motivos": ["⚖️ vendedor terceiro"] if ress else []}
if __name__ == "__main__":
    hoje = [l.split(",")[0] for l in open(sys.argv[2]).read().splitlines()[1:]] if len(sys.argv) > 2 else []
    for a in json.load(open(sys.argv[1])): print(a["titulo"], "->", json.dumps(revisar(a, hoje), ensure_ascii=False))
