#!/usr/bin/env python3
"""BOT 3 - TABELA ZAFFARI/PAO DE ACUCAR.

Toda rodada fixa (padrao 05:30, 11:30 e 17:30, horario de Sao Paulo):
  1. le a lista de produtos da tabela do Notion (a tabela manda: quais
     produtos, de quais topicos);
  2. consulta o preco atual de cada um no Zaffari (API publica de
     catalogo VTEX) e no Pao de Acucar;
  3. monta a tabela de precos e separa os POSTAVEIS (em promocao: preco
     abaixo do preco de lista no site, ou queda contra o ultimo preco
     registrado);
  4. grava data/tabela.json (ponte pro organizador) e manda a lista dos
     postaveis no grupo do Telegram (mutada, como tudo no grupo).

Esse bot NAO pesquisa marketplace (regra dela): so tabela e lista.

Secrets necessarios: NOTION_TOKEN (integracao interna dela) e
NOTION_TABLE_ID (id da base). Sem eles o script avisa e nao faz nada.
Telegram usa TELEGRAM_BOT_TOKEN/TELEGRAM_CHAT_ID, ou TABELA_BOT_TOKEN/
TABELA_CHAT_ID se um dia ela quiser um bot separado pra isso.
"""

import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "config.json"
SAIDA = ROOT / "data" / "tabela.json"
ESTADO = ROOT / "data" / "tabela_estado.json"
UA = "arara-azul-tabela/1.0"
NOTION_VERSION = "2025-09-03"

PANVEL_API = "https://www.panvel.com/api/v3/search?type=CSR&uf=RS"
ZAFFARI_API = ("https://www.zaffari.com.br/api/catalog_system/pub/products/"
               "search/?ft={termo}&_from=0&_to=2")
PAODEACUCAR_BUSCA = "https://www.paodeacucar.com/busca?qt={termo}"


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


# ------------------------------------------------------------------ notion

def notion_produtos(token, base_id, cfg):
    """Todas as linhas da tabela: [{nome, topico, tipo, paises, url}]."""
    campo_nome = cfg.get("campo_nome", "Name")
    campo_topico = cfg.get("campo_topico", "topicos")
    campo_tipo = cfg.get("campo_tipo", "Produto/Marca")
    campo_pais = cfg.get("campo_pais", "Países onde é vendido")
    filtro_tipo = cfg.get("filtro_tipo", "Produto")
    filtro_pais = cfg.get("filtro_pais", "BR")

    headers = {"Authorization": "Bearer " + token,
               "Notion-Version": NOTION_VERSION,
               "Content-Type": "application/json"}
    url = "https://api.notion.com/v1/data_sources/%s/query" % base_id
    linhas, cursor = [], None
    while True:
        corpo = {"page_size": 100}
        if cursor:
            corpo["start_cursor"] = cursor
        r = get_json(url, headers, "POST", corpo)
        for pg in r.get("results", []):
            props = pg.get("properties", {})
            nome = "".join(t.get("plain_text", "")
                           for t in props.get(campo_nome, {}).get("title", []))
            if not nome.strip():
                continue
            tipo = (props.get(campo_tipo, {}).get("select") or {}).get("name")
            if filtro_tipo and tipo and tipo != filtro_tipo:
                continue
            paises = [o.get("name") for o in
                      props.get(campo_pais, {}).get("multi_select", [])]
            if filtro_pais and paises and filtro_pais not in paises:
                continue
            topico = (props.get(campo_topico, {}).get("select") or {}).get("name")
            linhas.append({"nome": nome.strip(), "topico": topico,
                           "tipo": tipo, "paises": paises})
        if not r.get("has_more"):
            break
        cursor = r.get("next_cursor")
    return linhas


# ------------------------------------------------------------------ precos

def preco_zaffari(termo):
    """Primeiro resultado do catalogo VTEX do Zaffari, ou None."""
    try:
        r = get_json(ZAFFARI_API.format(termo=urllib.parse.quote(termo)))
    except Exception as e:
        print("zaffari falhou para '%s': %s" % (termo, e), file=sys.stderr)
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


# ---------------------------------------------------------------- telegram

def send_telegram(token, chat_id, texto):
    api = "https://api.telegram.org/bot%s/sendMessage" % token
    payload = json.dumps({
        "chat_id": chat_id,
        "text": texto,
        "disable_web_page_preview": True,
        "disable_notification": True,   # regra dela: tudo no grupo chega mutado
    }).encode("utf-8")
    req = urllib.request.Request(api, data=payload,
                                 headers={"Content-Type": "application/json",
                                          "User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return bool(json.loads(resp.read().decode("utf-8", "replace")).get("ok"))
    except Exception as e:
        print("Telegram falhou:", e, file=sys.stderr)
        return False


# -------------------------------------------------------------------- main

def main():
    cfg_all = load(CONFIG, {})
    cfg = cfg_all.get("tabela", {})
    if not cfg.get("ativado", True):
        print("tabela desativada no config.json")
        return

    tz = ZoneInfo(cfg.get("timezone", "America/Sao_Paulo"))
    agora = datetime.now(tz)
    hoje = agora.date().isoformat()
    agora_min = agora.hour * 60 + agora.minute
    horarios = cfg.get("horarios", ["05:30", "11:30", "17:30"])

    estado = load(ESTADO, {})
    feitos = estado.get("feitos", {}) if estado.get("data") == hoje else {}
    slot = None
    for h in horarios:
        if agora_min >= hhmm_para_min(h) and not feitos.get(h):
            slot = h
            break
    if slot is None:
        return

    token = os.environ.get("NOTION_TOKEN", "").strip()
    base_id = cfg.get("notion_table_id", "").strip() or os.environ.get("NOTION_TABLE_ID", "").strip()
    if not (token and base_id):
        print("NOTION_TOKEN/NOTION_TABLE_ID nao configurados; pulando a rodada das", slot)
        return  # nao marca como feito: quando o secret chegar, a rodada ainda roda

    produtos = notion_produtos(token, base_id, cfg)
    print("produtos na tabela do notion: %d" % len(produtos))

    anterior = estado.get("precos", {})
    tabela, postaveis = [], []
    for p in produtos:
        z = preco_zaffari(p["nome"])
        pv = preco_panvel(p["nome"])
        time.sleep(1)  # educado com a loja
        linha = {"nome": p["nome"], "topico": p["topico"],
                 "zaffari": z, "panvel": pv}
        tabela.append(linha)
        for loja, r in (("zaffari", z), ("panvel", pv)):
            if not r:
                continue
            em_promo = r.get("preco_de") and r["preco_de"] > r["preco"]
            ultimo = (anterior.get(p["nome"], {}).get(loja) or {}).get("preco")
            caiu = ultimo and r["preco"] < ultimo
            if em_promo or caiu:
                postaveis.append({
                    "titulo": r.get("titulo_loja") or p["nome"],
                    "preco": r["preco"],
                    "preco_de": r.get("preco_de") or ultimo,
                    "link_original": r.get("link"),
                    "marketplace": loja,
                    "veredito": "ok",
                    "topico": (p["topico"] or "geral").lower(),
                })
        anterior.setdefault(p["nome"], {})
        for loja, r in (("zaffari", z), ("panvel", pv)):
            if r:
                anterior[p["nome"]][loja] = {"preco": r["preco"],
                                             "preco_de": r.get("preco_de")}

    SAIDA.write_text(json.dumps({
        "gerado_em": agora.isoformat(),
        "slot": slot,
        "tabela": tabela,
        "postaveis": postaveis,
    }, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    feitos[slot] = True
    ESTADO.write_text(json.dumps({"data": hoje, "feitos": feitos,
                                  "precos": anterior}, ensure_ascii=False) + "\n",
                      encoding="utf-8")
    print("tabela das %s: %d produtos, %d postaveis" % (slot, len(tabela), len(postaveis)))

    if postaveis:
        linhas = ["\U0001f4cb Postaveis da rodada das %s (Zaffari/Pao de Acucar):" % slot, ""]
        for p in postaveis:
            de = " (de R$%.2f)" % p["preco_de"] if p.get("preco_de") else ""
            linhas.append("- %s: R$%.2f%s [%s]" % (p["titulo"][:80], p["preco"], de, p["marketplace"]))
        bot = (os.environ.get("TABELA_BOT_TOKEN", "").strip()
               or os.environ.get("TELEGRAM_BOT_TOKEN", "").strip())
        chat = (os.environ.get("TABELA_CHAT_ID", "").strip()
                or os.environ.get("TELEGRAM_CHAT_ID", "").strip())
        if bot and chat:
            ok = send_telegram(bot, chat, "\n".join(linhas)[:4000])
            print("lista enviada ao grupo:", ok)
        else:
            print("[dry-run] lista de postaveis pronta (sem token/chat_id)")


if __name__ == "__main__":
    main()
