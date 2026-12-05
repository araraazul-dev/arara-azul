#!/usr/bin/env python3
"""Especialista Shopee: acha ofertas na Shopee pelo API de afiliada dela.

Percorre o feed de ofertas da Shopee (productOfferV2 paginado; a busca
por keyword da API esta quebrada do lado deles, erro 10000) e classifica
cada produto nos topicos dela casando o nome com as palavras de
config.json -> topic_keywords. Filtra pelas regras (desconto minimo,
preco minimo, rating da loja, vendas, blacklist) e grava candidatos
novos em data/candidatos_shopee.json pra entrarem na fila de curadoria.

Roda no GitHub Actions (workflow especialista.yml). Credenciais da API
de afiliada em secrets SHOPEE_APP_ID e SHOPEE_SECRET (nunca no codigo).
Rodizio de paginas: cada run cobre uma fatia do feed
(estado em data/especialista_shopee_estado.json).
"""
import hashlib
import json
import os
import time
import urllib.request
from datetime import datetime
from zoneinfo import ZoneInfo

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG_PATH = os.path.join(ROOT, "config.json")
ESTADO_PATH = os.path.join(ROOT, "data", "especialista_shopee_estado.json")
CAND_PATH = os.path.join(ROOT, "data", "candidatos_shopee.json")

TZ = ZoneInfo("America/Sao_Paulo")
APP = os.environ.get("SHOPEE_APP_ID", "").strip()
SEC = os.environ.get("SHOPEE_SECRET", "").strip()
GRAPHQL = "https://open-api.affiliate.shopee.com.br/graphql"

PAGINAS_POR_RUN = 10
LIMITE_POR_PAGINA = 50
MAX_VISTOS = 20000
MAX_CANDIDATOS = 2000


def load_json(path, default):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default


def gql(query):
    payload = json.dumps({"query": query}, separators=(",", ":"))
    ts = str(int(time.time()))
    sig = hashlib.sha256((APP + ts + payload + SEC).encode()).hexdigest()
    req = urllib.request.Request(
        GRAPHQL, payload.encode(),
        {"Content-Type": "application/json",
         "Authorization": "SHA256 Credential=%s, Timestamp=%s, Signature=%s" % (APP, ts, sig)})
    try:
        with urllib.request.urlopen(req, timeout=25) as resp:
            return json.loads(resp.read().decode("utf-8", "replace"))
    except urllib.error.HTTPError as e:
        return json.loads(e.read().decode("utf-8", "replace"))


def num(v, default=0.0):
    try:
        return float(v)
    except (TypeError, ValueError):
        return default


def pagina(page):
    q = ('{ productOfferV2(sortType:2, page:%d, limit:%d) { nodes { itemId '
         'productName price priceMin priceMax priceDiscountRate commission '
         'commissionRate offerLink productLink imageUrl shopName ratingStar '
         'sales } pageInfo { hasNextPage } } }' % (page, LIMITE_POR_PAGINA))
    r = gql(q)
    if r.get("errors"):
        print("erro na pagina %d: %s" % (page, r["errors"][0].get("message", "?")[:120]))
        return [], False
    po = (r.get("data") or {}).get("productOfferV2") or {}
    return po.get("nodes") or [], bool((po.get("pageInfo") or {}).get("hasNextPage"))


def topico_do(nome_l, topic_kw):
    for topico, kws in topic_kw.items():
        for kw in kws:
            if kw.strip() and kw in nome_l:
                return topico, kw
    return None, None


def main():
    cfg_all = load_json(CONFIG_PATH, {})
    cfg = cfg_all.get("especialista_shopee", {})
    if not cfg.get("ativado", False):
        print("especialista shopee desativado no config")
        return
    if not APP or not SEC:
        print("sem credenciais (SHOPEE_APP_ID/SHOPEE_SECRET)")
        return

    topic_kw = cfg_all.get("topic_keywords", {})
    blacklist = [t.lower() for t in cfg_all.get("blacklist_termos", [])]
    excluidas = [t.lower() for t in cfg_all.get("excluded_keywords", [])]
    bloqueadas = blacklist + excluidas

    desconto_min = float(cfg.get("desconto_min_pct", 30))
    preco_min = float(cfg.get("preco_min", 10))
    rating_min = float(cfg.get("rating_min", 4.5))
    vendas_min = int(cfg.get("vendas_min", 50))

    # rodizio de paginas do feed por estado
    estado = load_json(ESTADO_PATH, {"pagina": 1, "vistos": []})
    pagina_ini = int(estado.get("pagina", 1))
    vistos = set(estado.get("vistos", []))

    candidatos = load_json(CAND_PATH, [])
    novos = 0
    agora = datetime.now(TZ).isoformat(timespec="seconds")
    paginas_lidas = 0
    tem_proxima = True

    for i in range(PAGINAS_POR_RUN):
        if not tem_proxima:
            break
        nodes, tem_proxima = pagina(pagina_ini + i)
        paginas_lidas += 1
        for n in nodes:
            item = str(n.get("itemId") or "")
            if not item or item in vistos:
                continue
            nome = (n.get("productName") or "").strip()
            nome_l = nome.lower()
            if any(b in nome_l for b in bloqueadas):
                continue
            topico, kw = topico_do(nome_l, topic_kw)
            if not topico:
                continue
            desconto = num(n.get("priceDiscountRate"))
            preco = num(n.get("price")) or num(n.get("priceMin"))
            preco_max = num(n.get("priceMax")) or preco
            rating = num(n.get("ratingStar"))
            vendas = int(num(n.get("sales")))
            if desconto < desconto_min or preco < preco_min:
                continue
            if rating and rating < rating_min:
                continue
            if vendas < vendas_min:
                continue
            de = round(preco / (1 - desconto / 100), 2) if desconto < 100 else preco_max
            candidatos.append({
                "id": "shopee:%s" % item,
                "fonte": "shopee",
                "topico": topico,
                "keyword": kw,
                "nome": nome,
                "preco": preco,
                "de": de,
                "desconto_pct": desconto,
                "loja": n.get("shopName") or "",
                "rating": rating,
                "vendas": vendas,
                "comissao_pct": round(num(n.get("commissionRate")) * 100, 2),
                "link": n.get("offerLink") or n.get("productLink") or "",
                "imagem": n.get("imageUrl") or "",
                "ts": agora,
            })
            vistos.add(item)
            novos += 1
        if not nodes and not tem_proxima:
            pagina_ini = 0  # fim do feed: recomeca na proxima run
        time.sleep(1)

    estado = {"pagina": pagina_ini + paginas_lidas,
              "vistos": list(vistos)[-MAX_VISTOS:]}
    candidatos = candidatos[-MAX_CANDIDATOS:]

    os.makedirs(os.path.dirname(ESTADO_PATH), exist_ok=True)
    with open(ESTADO_PATH, "w", encoding="utf-8") as f:
        json.dump(estado, f, ensure_ascii=False)
    with open(CAND_PATH, "w", encoding="utf-8") as f:
        json.dump(candidatos, f, ensure_ascii=False, indent=1)
    print("paginas: %d | novos candidatos: %d | total na fila: %d"
          % (paginas_lidas, novos, len(candidatos)))


if __name__ == "__main__":
    main()
