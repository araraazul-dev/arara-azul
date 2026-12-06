"""Dedupe por produto/modelo + OFERTA (regra dela 67512673). Sem prazo fixo.

Mesmo produto so volta ao grupo se a oferta mudou de forma relevante:
  - preco menor que o MENOR preco ja postado desse produto (queda >= queda_minima_pct), ou
  - cupom/condicao nova que ainda nao tinha sido postada para ele.
Mesmo preco, preco maior ou mesma condicao = duplicado.
historico: lista de dicts {"chave": str, "preco": float, "cond": str} (um por post).
chave = produto/modelo normalizado (use chave_produto()).
"""
import json, re, unicodedata
from pathlib import Path

CFG = json.load(open(Path(__file__).resolve().parent.parent / "data" / "config_regras.json"))["dedupe"]

def chave_produto(nome):
    s = unicodedata.normalize("NFKD", nome.lower()).encode("ascii", "ignore").decode()
    return " ".join(sorted(re.findall(r"[a-z0-9]+", s)))

def eh_duplicado(chave, preco, cond, historico):
    """Retorna (duplicado: bool, motivo: str)."""
    ant = [h for h in historico if h["chave"] == chave]
    if not ant:
        return False, "produto novo"
    menor = min(h["preco"] for h in ant)
    if preco <= menor * (1 - CFG["queda_minima_pct"] / 100.0):
        return False, "oferta melhor (R$%.2f < R$%.2f ja postado)" % (preco, menor)
    c = (cond or "").strip().lower()
    if CFG.get("cupom_novo_conta") and c and c not in {(h.get("cond") or "").strip().lower() for h in ant}:
        return False, "condicao/cupom novo"
    return True, "mesma oferta ja postada (menor R$%.2f)" % menor
