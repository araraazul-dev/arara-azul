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
# Regra dela: lista FECHADA de marcas de cabelo/higiene que vao para MERCADO (10); fora da lista = FARMACIA (15)
CABELO = ("shampoo", "condicionador", "mascara capilar", "leave-in", "leave in", "creme de pentear", "creme para pentear", "mascara de cabelo")
def _marcas():
    p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "marcas_mercado_cabelo.json")
    return [n(x) for x in json.load(open(p))["mercado"]]
def revisar(titulo, topico_id):
    t = n(titulo)
    if any(c in t for c in CABELO) or "elseve" in t:
        esperado = 10 if any(m in t for m in _marcas()) else 15
        return ("OK (cabelo: %s %d)" if esperado == topico_id else "ERRADO: cabelo esperado %d, esta em %d") % ((("lista fechada" if esperado == 10 else "fora da lista"), topico_id) if esperado == topico_id else (esperado, topico_id))
    return revisar_taxonomia(titulo, topico_id)
def revisar_taxonomia(titulo, topico_id):
    t, a = classificar(titulo)
    if not t: return "SEM-MATCH (olho humano na lista)"
    if IDS.get(t) == topico_id: return "OK (%s %d)" % (t, topico_id)
    outros = [IDS[x] for x in a if IDS.get(x) == topico_id]
    if outros: return "OK-AMBIGUO (cabe em %s)" % ", ".join(a)
    return "ERRADO: esperado %s (%d), esta em %d" % (t, IDS[t], topico_id)
if __name__ == "__main__": print(revisar(sys.argv[1], int(sys.argv[2])))
