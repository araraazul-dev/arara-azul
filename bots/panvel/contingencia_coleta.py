#!/usr/bin/env python3
"""PANVEL - coleta de contingencia (quando a auto-cadeia do GitHub falha).
Roda fora do Actions (ex.: sandbox do agente). Uma fatia de grupos por
chamada, para caber em limites curtos de execucao; os JSONs de saida
alimentam o monta_tabela.py.

Uso: python3 contingencia_coleta.py INICIO:FIM saida.json
     (indices sobre a lista de grupos descricao_da_categoria_2, derivada
     ao vivo da faceta da busca; 69 grupos em dez/2026. Fatias de ~17-34
     grupos levam ~45-80s cada.)
Saida: JSON no formato do coletor ([{c,n,b,p,l,e}, ...])."""
import json, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from curl_cffi import requests
import coletor

ini, fim = sys.argv[1].split(":")
saida = sys.argv[2]

sessao = requests.Session(impersonate="chrome")
sessao.get(coletor.HOME, timeout=40)
d = coletor.busca(sessao, coletor.base_body(por_pagina=1))
faceta = next((f for f in (d.get("filters") or []) if f.get("name") == "descricao_da_categoria_2"), None)
todos = sorted({v["filterValue"] for v in (faceta or {}).get("filters", [])})
grupos = todos[int(ini):int(fim)]

itens, erros = [], []
for g in grupos:
    try:
        pagina, total = 1, 1
        while pagina <= total and pagina <= 100:
            d = coletor.busca(sessao, coletor.base_body(grupo=g, pagina=pagina))
            total = d.get("totalPages") or 1
            for i in (d.get("items") or []):
                pr = i.get("price") or {}
                itens.append({"c": i.get("panvelCode"), "n": i.get("name"), "b": i.get("brandName") or "",
                              "p": pr.get("originalPrice") or pr.get("dealPrice") or 0, "l": i.get("link") or "",
                              "e": (i.get("event") or {}).get("itemCategory1") or ""})
            pagina += 1
            time.sleep(0.3)
    except Exception as e:
        erros.append("%s: %s" % (g, e))
Path(saida).write_text(json.dumps(itens, ensure_ascii=False))
print("fatia %s: %d grupos, %d itens, erros: %s" % (sys.argv[1], len(grupos), len(itens), erros))
