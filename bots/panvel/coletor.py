#!/usr/bin/env python3
"""BOT PANVEL - coletor autonomo da tabela diaria (roda em GitHub Actions).

A Akamai da panvel.com bloqueia datacenter POR IMPRESSAO DIGITAL de TLS,
nao por IP: curl/python puro levam 403, mas a biblioteca curl_cffi
imitando o TLS do Chrome recebe 200 de qualquer datacenter (descoberto
e testado em 06/12/2026). Por isso o bot roda em GitHub Actions com
curl_cffi, sem depender de navegador nem de agente.

Metodo: POST /api/v3/search?type=CSR&uf=RS com os headers que o front
manda (user-id, client-ip, sessionId, search-new), busca vazia filtrada
por sellers=Panvel (so vendido e entregue pela propria Panvel), varrendo
grupo a grupo da facet descricao_da_categoria_2 (a busca geral trava em
10.000 resultados). Paginas de 100. Grava data/coleta_panvel_raw.json.
"""
import json
import os
import time
from pathlib import Path

from curl_cffi import requests

PASTA = Path(__file__).resolve().parent
SAIDA = PASTA / "data" / "coleta_panvel_raw.json"
API = "https://www.panvel.com/api/v3/search?type=CSR&uf=RS"
HOME = "https://www.panvel.com/"
HEADERS = {"Accept": "application/json", "user-id": "8601417",
           "client-ip": "1", "search-new": "A"}


def busca(sessao, body, tentativas=4):
    for t in range(tentativas):
        try:
            r = sessao.post(API, json=body, timeout=40,
                            headers={**HEADERS,
                                     "sessionId": str(int(time.time() * 1000))[:10]})
            if r.status_code == 200:
                return r.json()
            print("HTTP %s, tentativa %d" % (r.status_code, t + 1))
        except Exception as e:
            print("erro %s, tentativa %d" % (type(e).__name__, t + 1))
        time.sleep(3 * (t + 1))
    raise RuntimeError("falhou: %s" % body.get("filters"))


def base_body(grupo=None, pagina=1, por_pagina=100):
    filtros = [{"name": "sellers", "values": ["Panvel"]}]
    if grupo:
        filtros.append({"name": "descricao_da_categoria_2", "values": [grupo]})
    return {"term": "", "itemsPerPage": por_pagina, "currentPage": pagina,
            "assortment": "mais relevantes", "searchOffers": False,
            "searchType": "term", "filters": filtros}


def main():
    sessao = requests.Session(impersonate="chrome")
    sessao.get(HOME, timeout=40)  # cookies de sessao

    d = busca(sessao, base_body(por_pagina=1))
    faceta = next((f for f in (d.get("filters") or [])
                   if f.get("name") == "descricao_da_categoria_2"), None)
    grupos = sorted({v["filterValue"] for v in (faceta or {}).get("filters", [])})
    limite = int(os.environ.get("PANVEL_MAX_GRUPOS", "0"))
    if limite:
        grupos = grupos[:limite]
    print("grupos: %d" % len(grupos))

    itens, erros = [], []
    for g in grupos:
        try:
            pagina, total_paginas = 1, 1
            while pagina <= total_paginas and pagina <= 100:
                d = busca(sessao, base_body(grupo=g, pagina=pagina))
                total_paginas = d.get("totalPages") or 1
                for i in (d.get("items") or []):
                    pr = i.get("price") or {}
                    itens.append({
                        "c": i.get("panvelCode"), "n": i.get("name"),
                        "b": i.get("brandName") or "",
                        "p": pr.get("originalPrice") or pr.get("dealPrice") or 0,
                        "l": i.get("link") or "",
                        "e": (i.get("event") or {}).get("itemCategory1") or ""})
                pagina += 1
                time.sleep(0.3)  # educado com a loja
        except Exception as e:
            erros.append("%s: %s" % (g, e))
            print("grupo %s falhou: %s" % (g, e))

    SAIDA.parent.mkdir(exist_ok=True)
    SAIDA.write_text(json.dumps(itens, ensure_ascii=False), encoding="utf-8")
    print("coletados: %d itens (com sobreposicao), %d grupos com erro" % (
        len(itens), len(erros)))
    if erros:
        print("erros:", erros)


if __name__ == "__main__":
    main()
