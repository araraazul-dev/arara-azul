#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Revisor de TOPICO: diz em que topico o produto fica, pela taxonomia dela (taxonomia.json).
Uso: revisor_topico.py 'titulo' TOPICO_ATUAL  -> OK / ERRADO (esperado X) / SEM-MATCH"""
import json, os, re, sys, unicodedata
IDS = {"Mercado":10,"Calçados":13,"Domésticos":14,"Farmácia":15,"Moda":16,"Pets":17,"Camping":18,"Carros":19,"Eletrônicos":20,"Viagens":21,"Unhas":22,"Makes":23,"Cosméticos":24,"Esotéricos":25,"Hobbies":26,"Serviços":27,"Livros":28,"Acessórios":29,"Esportes":30,"Jardinagem":35,"Grow":36,"Bazar":131}
def n(s): return unicodedata.normalize("NFD", s.lower()).encode("ascii", "ignore").decode()
def carregar(p=None):
    p = p or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "taxonomia.json")
    T = json.load(open(p)); idx = []
    for t, subs in T.items():
        for s, items in subs.items():
            for it in items: idx.append((n(it), t, s))
    return idx
def classificar(titulo, idx=None):
    idx = idx or carregar(); tt = " " + n(titulo) + " "; achados = {}
    for it, t, s in idx:
        base = it.rstrip("s")
        if len(base) >= 4 and (" " + base) in tt: achados.setdefault(t, []).append((len(it), s, it))
    if not achados: return None, {}
    melhor = max(achados, key=lambda t: max(x[0] for x in achados[t]))
    return melhor, achados
# Excecoes dela (regras explicitas, vencem a taxonomia)
EXCECOES = {"elseve": 10}  # 67238986: elseve nas proximas vai em MERCADO
def revisar(titulo, topico_id):
    for k, v in EXCECOES.items():
        if k in n(titulo): return "OK (excecao dela: %s -> %d)" % (k, v) if v == topico_id else "ERRADO: esperado excecao dela %s -> %d, esta em %d" % (k, v, topico_id)
    t, a = classificar(titulo)
    if not t: return "SEM-MATCH (olho humano na lista)"
    if IDS.get(t) == topico_id: return "OK (%s %d)" % (t, topico_id)
    outros = [IDS[x] for x in a if IDS.get(x) == topico_id]
    if outros: return "OK-AMBIGUO (cabe em %s)" % ", ".join(a)
    return "ERRADO: esperado %s (%d), esta em %d" % (t, IDS[t], topico_id)
if __name__ == "__main__": print(revisar(sys.argv[1], int(sys.argv[2])))
