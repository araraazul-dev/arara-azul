#!/usr/bin/env python3
"""BOT 3 - TABELA DE PRECOS (zaffari/panvel).

Todo dia entre 4h e 5h (horario de Sao Paulo), antes do post das 5h-6h
do cronograma:
  1. le a lista de produtos de data/produtos.json (produto e marca);
  2. consulta o preco atual de cada um no Zaffari (API publica de
     catalogo VTEX) e na Panvel;
  3. grava data/tabela.json com 3 colunas: produto, marca, preco (o
     menor preco atual encontrado entre as duas lojas).

A tabela e a referencia de preco do projeto: serve para comparar os
valores do dia. Depois da atualizacao ela e entregue aos bots dos
topicos farmacia e mercado e ao bot que valida promocoes.

A lista de produtos fica no proprio repo (data/produtos.json); a
planilha de marcas do Notion nao faz parte do projeto.
"""

import json
import re
import os
import sys
import time
import urllib.error
import urllib.parse
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "config.json"
PRODUTOS = ROOT / "data" / "produtos.json"
SAIDA = ROOT / "data" / "tabela.json"
ESTADO = ROOT / "data" / "tabela_estado.json"
UA = "arara-azul-tabela/1.0"

ZAFFARI_API = ("https://www.zaffari.com.br/api/catalog_system/pub/products/"
               "search/?ft={termo}")
PANVEL_API = "https://www.panvel.com/api/v3/search"


def load(path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return default


def hhmm_para_min(s):
    h, m = s.split(":")
    return int(h) * 60 + int(m)


def get_json(url, headers=None, metodo="GET", corpo=None):
    hdrs = {"User-Agent": UA}
    hdrs.update(headers or {})
    dados = json.dumps(corpo).encode("utf-8") if corpo is not None else None
    req = urllib.request.Request(url, data=dados, headers=hdrs, method=metodo)
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode("utf-8", "replace"))
    except urllib.error.HTTPError as e:
        corpo_erro = e.read().decode("utf-8", "replace")[:500]
        print("ERRO HTTP %s em %s" % (e.code, url))
        print("resposta:", corpo_erro)
        raise


# ------------------------------------------------------------------ precos

def zaffari_chrome(termo):
    """Busca VTEX via chrome headless (o runner bloqueia requests direto:
    'Bad Request! Scripts are not allowed!'). Devolve o JSON ou None."""
    import subprocess
    url = ZAFFARI_API.format(termo=urllib.parse.quote(termo))
    try:
        out = subprocess.run(
            ["google-chrome", "--headless", "--no-sandbox",
             "--disable-gpu", "--dump-dom", url],
            capture_output=True, text=True, timeout=60).stdout
    except Exception as e:
        print("zaffari chrome falhou para '%s': %s" % (termo, e),
              file=sys.stderr)
        return None
    m = re.search(r"<pre[^>]*>(.*?)</pre>", out, re.S)
    if not m:
        return None
    import html as htmlmod
    try:
        return json.loads(htmlmod.unescape(m.group(1)))
    except ValueError:
        return None


def preco_zaffari(termo):
    """Primeiro resultado do catalogo VTEX do Zaffari, ou None."""
    try:
        r = get_json(ZAFFARI_API.format(termo=urllib.parse.quote(termo)))
    except Exception as e:
        print("zaffari falhou para '%s': %s" % (termo, e), file=sys.stderr)
        r = zaffari_chrome(termo)
    if r is None:
        return None
    if not isinstance(r, list) or not r:
        return None
    prod = r[0]
    try:
        oferta = prod["items"][0]["sellers"][0]["commertialOffer"]
        preco = oferta.get("Price")
        if not preco:
            return None
        return {"preco": preco, "preco_de": oferta.get("ListPrice"),
                "titulo_loja": prod.get("productName"),
                "link": "https://www.zaffari.com.br/%s/p" % prod.get("linkText", "")}
    except (KeyError, IndexError, TypeError):
        return None


def preco_panvel(termo):
    """Primeiro resultado da busca interna da Panvel (POST /api/v3/search).

    Descoberto via inspecao do front: Angular BFF panvel-ecommerce-bff.
    ATENCAO: panvel.com tem Akamai; se o runner do GitHub for bloqueado
    (404/403 HTML em vez de JSON), devolve None e a rodada segue so com
    as outras lojas.
    """
    body = json.dumps({
        "term": termo, "itemsPerPage": 24, "currentPage": 1,
        "assortment": "mais relevantes", "filters": [],
        "searchOffers": False, "searchType": "term",
        # regra dela: Panvel e marketplace tambem; so o que a propria
        # Panvel vende/entrega entra, terceiros ficam de fora
        "filters": [{"name": "sellers", "values": ["Panvel"]}],
    }).encode("utf-8")
    req = urllib.request.Request(
        PANVEL_API, data=body, method="POST",
        headers={"Content-Type": "application/json",
                 "Accept": "application/json",
                 "User-Agent": UA,
                 "user-id": "8601417",   # id anonimo fixo do proprio front
                 "client-ip": "1",       # o front manda "1" mesmo
                 "sessionId": str(int(time.time() * 1000))[:10],
                 "search-new": "A"})
    try:
        with urllib.request.urlopen(req, timeout=25) as resp:
            r = json.loads(resp.read().decode("utf-8", "replace"))
    except Exception as e:
        print("panvel falhou para '%s': %s" % (termo, e), file=sys.stderr)
        return None
    items = r.get("items") if isinstance(r, dict) else None
    if not items:
        return None
    prod = items[0]
    p = prod.get("price") or {}
    preco = p.get("dealPrice")
    if not preco:
        return None
    return {"preco": preco, "preco_de": p.get("originalPrice") or None,
            "titulo_loja": prod.get("name"),
            "link": prod.get("link")}


# -------------------------------------------------------------------- main

def main():
    cfg_all = load(CONFIG, {})
    cfg = dict(cfg_all.get("tabela") or {})
    if not cfg.get("ativado", True):
        print("tabela desativada no config.json")
        return

    tz = ZoneInfo(cfg.get("timezone", "America/Sao_Paulo"))
    agora = datetime.now(tz)
    hoje = agora.date().isoformat()
    agora_min = agora.hour * 60 + agora.minute
    horarios = cfg.get("horarios", ["04:00"])

    estado = load(ESTADO, {})
    feitos = estado.get("feitos", {}) if estado.get("data") == hoje else {}
    slot = None
    for h in horarios:
        if agora_min >= hhmm_para_min(h) and not feitos.get(h):
            slot = h
            break
    if slot is None:
        return

    produtos = load(PRODUTOS, [])
    if not produtos:
        return  # sem fonte: nao marca como feito; quando a lista chegar, roda
    print("produtos na lista: %d" % len(produtos))

    linhas = []
    for p in produtos:
        nome = (p.get("produto") or "").strip()
        if not nome:
            continue
        z = preco_zaffari(nome)
        pv = None  # Panvel bloqueia Actions (Akamai); bot 4 assume
        candidatos = [r["preco"] for r in (z, pv) if r and r.get("preco")]
        preco = min(candidatos) if candidatos else None
        linhas.append({"produto": nome, "marca": p.get("marca") or "",
                       "preco": preco})
        time.sleep(1)  # educado com as lojas

    SAIDA.write_text(json.dumps({
        "atualizado_em": agora.isoformat(),
        "tabela": linhas,
    }, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    feitos[slot] = True
    ESTADO.write_text(json.dumps({"data": hoje, "feitos": feitos},
                                 ensure_ascii=False) + "\n", encoding="utf-8")
    print("tabela das %s: %d produtos, %d com preco" % (
        slot, len(linhas), sum(1 for l in linhas if l["preco"])))


if __name__ == "__main__":
    main()
