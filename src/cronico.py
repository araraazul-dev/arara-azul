#!/usr/bin/env python3
"""Preco CRONICO (habitual/cheio) de referencia: Zaffari, Panvel (e Sephora quando houver tabela).

Regra dela (67442137): o revisor compara o valor ANUNCIADO no post com o preco cronico do
produto e monta o "de:" a partir dele (o mais alto CONFIAVEL, regra 4 do padrao), nao do
"de" do post. Sem cronico confiavel = descarta.

Casamento conservador (nada de chute): marca igual (quando a referencia tem marca) + todas
as palavras significativas do nome da referencia presentes no produto + mesma gramatura
(quando as duas tem). Mais de uma referencia casando: usa o MAIOR preco cheio entre elas,
desde que as referencias nao difiram mais de 25% entre si; senao ambiguo = sem cronico.
"""
import json, re, unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FONTES = [  # (loja, arquivo, lista, campo_nome, campo_marca, campo_preco)
    ("zaffari", "bots/zaffari/tabela_zaffari.json", "linhas", "produto", "marca", "preco_cheio"),
    ("zaffari", "data/tabela_zaffari.json", "linhas", "produto", "marca", "preco_cheio"),
    ("panvel", "bots/panvel/data/tabela_panvel.json", "tabela", "produto", "marca", "preco"),
    ("sephora", "bots/sephora/data/tabela_sephora.json", "tabela", "produto", "marca", "preco"),
    ("zaffari", "data/tabela.json", "tabela", "produto", "marca", "preco"),
]
STOP = {"de", "da", "do", "das", "dos", "com", "para", "e", "em", "a", "o", "c", "kit", "un", "und", "unidades"}
_cache = None

def norm(s):
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9 ]", " ", s)

def gramatura(s):
    m = re.search(r"(\d+(?:[.,]\d+)?)\s*(kg|g|mg|ml|l|lt|unidades|unidade|und|un)\b", norm(s).replace(",", "."))
    if not m: return None
    v, u = float(m.group(1)), m.group(2)
    if u == "kg": v, u = v * 1000, "g"
    if u in ("l", "lt"): v, u = v * 1000, "ml"
    if u in ("unidades", "unidade", "und"): u = "un"
    return (round(v, 1), u)

def tokens(s):
    return {t for t in norm(s).split() if t not in STOP and not re.fullmatch(r"\d+(?:\s?(kg|g|ml|l))?", t)}

def carregar():
    global _cache
    if _cache is not None: return _cache
    out = []
    for loja, arq, lista, cn, cm, cp in FONTES:
        p = ROOT / arq
        if not p.exists(): continue
        try: d = json.loads(p.read_text(encoding="utf-8"))
        except ValueError: continue
        for x in d.get(lista, []):
            preco = x.get(cp)
            if not preco or not x.get(cn): continue
            out.append({"loja": loja, "nome": x[cn].strip(), "marca": norm(x.get(cm) or "").strip(),
                        "tok": tokens(x[cn]), "gram": gramatura(x[cn]), "preco": float(preco)})
    _cache = out
    return out

def cronico(nome_produto, por=None):
    """Retorna (preco_cronico, loja, nome_referencia) ou None. Se 'por' vier, exige cronico > por."""
    nn = norm(nome_produto); tk = tokens(nome_produto); g = gramatura(nome_produto)
    achados = []
    for r in carregar():
        if len(r["tok"]) < 2 or not r["tok"] <= tk: continue
        if r["marca"] and r["marca"] not in nn: continue
        if r["gram"] and g and r["gram"] != g: continue
        if r["gram"] and not g: continue
        achados.append(r)
    if not achados: return None
    ps = [a["preco"] for a in achados]
    if max(ps) > 1.25 * min(ps): return None  # referencias discordam: ambiguo
    a = max(achados, key=lambda x: x["preco"])
    if por is not None and a["preco"] <= por: return None
    return a["preco"], a["loja"], a["nome"]


def historico(nome_produto, por=None):
    """Preco cheio mais alto ja visto em posts anteriores do MESMO produto (data/posted.json).
    Casamento conservador: todas as palavras do titulo anterior estao no produto, mesma gramatura."""
    try:
        posts = json.loads((ROOT / "data" / "posted.json").read_text(encoding="utf-8"))
    except Exception:
        return None
    tk = tokens(nome_produto); g = gramatura(nome_produto)
    vals = []
    for x in posts:
        t = (x.get("texto_original") or x.get("titulo") or "")
        tt = tokens(t)
        if len(tk) < 3 or not tk <= tt: continue
        if g and gramatura(t) != g: continue
        for k in ("preco_de",):
            v = x.get(k)
            if isinstance(v, (int, float)) and v > 0: vals.append(float(v))
    if not vals: return None
    mx = max(vals)
    if por is not None and mx <= por: return None
    return mx
