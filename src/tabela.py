#!/usr/bin/env python3
"""BOT 3 - TABELA ZAFFARI/PANVEL.

Toda rodada fixa (padrao 05:30, 11:30 e 17:30, horario de Sao Paulo):
  1. le a lista de produtos do arquivo data/produtos/parte-*.json
     (exportacao da base dela, feita pelo Instinct — o bot NAO chama a
     API do Notion);
  2. consulta o preco atual de cada um no Zaffari (API publica de
     catalogo VTEX) e na Panvel;
  3. monta a tabela de precos e separa os POSTAVEIS (em promocao: preco
     abaixo do preco de lista no site, ou queda contra o ultimo preco
     registrado) — e so se a oferta do Mercado Livre estiver mais barata
     que a referencia, comparando por PRECO UNITARIO (kits contam);
  4. link do post = oferta mais barata do Mercado Livre (mercado/
     mercearia: canal Full Super primeiro); Zaffari/Panvel NUNCA viram
     link, sao so referencia de preco cheio (regras dela);
  5. grava data/tabela.json (ponte pro organizador) e manda a lista dos
     postaveis no grupo do Telegram (mutada, como tudo no grupo).

Telegram usa TELEGRAM_BOT_TOKEN/TELEGRAM_CHAT_ID, ou TABELA_BOT_TOKEN/
TABELA_CHAT_ID se um dia ela quiser um bot separado pra isso.
"""

import json
import re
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

PANVEL_API = "https://www.panvel.com/api/v3/search?type=CSR&uf=RS"
ZAFFARI_API = ("https://www.zaffari.com.br/api/catalog_system/pub/products/"
               "search/?ft={termo}&_from=0&_to=2")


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

def produtos_arquivo(cfg):
    """Le data/produtos/parte-*.json (exportacao da base do Notion feita
    pelo Instinct, em partes pra caber no editor do GitHub) e aplica os
    mesmos filtros de tipo/pais do config."""
    dados = []
    for parte in sorted((ROOT / "data" / "produtos").glob("parte-*.json")):
        trecho = load(parte, None)
        if isinstance(trecho, list):
            dados.extend(trecho)
    if not dados:
        print("data/produtos/parte-*.json ausente ou invalido; pulando a rodada")
        return []
    filtro_tipo = cfg.get("filtro_tipo", "Produto")
    filtro_pais = cfg.get("filtro_pais", "BR")
    linhas = []
    bl = [t.lower() for t in (cfg.get("blacklist_termos") or [])]
    for p in dados:
        nome = (p.get("nome") or "").strip()
        if not nome:
            continue
        if any(t in nome.lower() for t in bl):
            continue  # blacklist dela: nunca posta (ex.: sementes)
        tipo = p.get("tipo")
        if filtro_tipo and tipo and tipo != filtro_tipo:
            continue
        paises = p.get("paises") or []
        if filtro_pais and paises and filtro_pais not in paises:
            continue
        linhas.append({"nome": nome, "topico": p.get("topico"),
                       "tipo": tipo, "paises": paises})
    return linhas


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


ML_API = "https://api.mercadolibre.com/sites/MLB/search?q={termo}&limit=5"


RE_UNIDADES = re.compile(
    r"(?:kit|pack|cx|caixa|leve|fardo)\D{0,4}(\d{1,3})"
    r"|(\d{1,3})\s*(?:un(?:idades)?|rolos|latas|potes|garrafas)\b"
    r"|\b(\d{1,3})\s*x\b", re.I)


def unidades_kit(titulo):
    """Quantas unidades a oferta traz (pacotao/kit conta — regra dela).
    Extrai de padroes tipo 'kit 10', '10 unidades', '12x', 'caixa 24'.
    Retorna 1 quando o titulo nao indica multiplo."""
    if not titulo:
        return 1
    m = RE_UNIDADES.search(titulo)
    if not m:
        return 1
    n = next((int(g) for g in m.groups() if g), 1)
    return n if 1 < n <= 500 else 1


def preco_unitario(item):
    n = unidades_kit(item.get("title"))
    p = item.get("price")
    return (p / n) if p else None


def oferta_ml(termo, topico=None):
    """Oferta mais barata do Mercado Livre pro termo (API publica, sem
    afiliado — a conversao pro link dela e feita pelo posts agent).
    Regra dela: o link do post NUNCA e Zaffari/Panvel (so referencia de
    preco cheio); e sempre a oferta mais barata da internet. Prefere
    loja oficial; senao, a mais barata.
    Regra dela (mercado/mercearia): pra itens de supermercado, prioriza
    o canal Full Super (logistica fulfillment / oficial de mercado) —
    marketplace geral so se nao houver oferta no canal de supermercado."""
    try:
        r = get_json(ML_API.format(termo=urllib.parse.quote(termo)))
    except Exception as e:
        print("ml falhou para '%s': %s" % (termo, e), file=sys.stderr)
        return None
    itens = r.get("results") or []
    if not itens:
        return None
    pool = itens
    if (topico or "").strip().lower() in ("mercado", "mercearia"):
        full = [i for i in itens
                if (i.get("shipping") or {}).get("logistic_type") == "fulfillment"]
        if full:
            pool = full  # Full Super primeiro; geral so se nao houver
    oficiais = [i for i in pool if i.get("official_store_id")]
    escolhido = min(oficiais or pool,
                    key=lambda i: preco_unitario(i) or 1e18)
    if not escolhido.get("permalink"):
        return None
    unid = unidades_kit(escolhido.get("title"))
    return {"titulo": escolhido.get("title"), "preco": escolhido.get("price"),
            "preco_unitario": preco_unitario(escolhido),
            "unidades": unid,
            "link": escolhido.get("permalink"),
            "oficial": bool(escolhido.get("official_store_id"))}


# -------------------------------------------------------------------- main


TOPICOS_ZAFFARI = ("mercado", "mercearia", "farmacia", "farmácia")
STOP = {"de","da","do","com","para","em","e","a","o","kit","un","g","kg","ml","l","x"}


def _toks(s):
    import unicodedata
    s = unicodedata.normalize("NFD", s or "").encode("ascii", "ignore").decode().lower()
    return {t for t in re.findall(r"[a-z]{3,}", s) if t not in STOP}


def zaffari_ok(nome, topico):
    """So mercado/farmacia; exige que >=60% das palavras do termo apareçam
    no titulo achado (evita 'terra de diatomaceas' virar 'beterraba')."""
    if (topico or "").strip().lower() not in TOPICOS_ZAFFARI:
        return None
    z = preco_zaffari(nome)
    if not z:
        return None
    a = _toks(nome)
    if not a:
        return None
    if len(a & _toks(z.get("titulo_loja"))) / len(a) < 0.6:
        return None
    return z


def main():
    cfg_all = load(CONFIG, {})
    cfg = cfg_all.get("tabela", {})
    cfg.setdefault("blacklist_termos", cfg_all.get("blacklist_termos", []))
    bl = [t.lower() for t in (cfg.get("blacklist_termos") or [])]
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

    produtos = produtos_arquivo(cfg)
    if not produtos:
        return  # nao marca como feito: quando o arquivo chegar, a rodada roda
    print("produtos no arquivo (exportacao notion): %d" % len(produtos))

    anterior = estado.get("precos", {})
    tabela, postaveis = [], []
    for p in produtos:
        z = zaffari_ok(p["nome"], p.get("topico"))
        pv = None  # Panvel bloqueia Actions (Akamai); bot 4 assume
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
                oferta = oferta_ml(p["nome"], p.get("topico"))
                if not oferta or not oferta.get("link"):
                    continue  # sem oferta de marketplace, nao posta (regra dela)
                if any(t in (oferta.get("titulo") or "").lower() for t in bl):
                    continue  # blacklist: nunca posta
                preco_ref = r.get("preco_de") or ultimo
                preco_cmp = oferta.get("preco_unitario") or oferta.get("preco")
                if (not preco_ref or not preco_cmp
                        or preco_cmp >= preco_ref):
                    continue  # ML mais caro que a referencia (unitario): nao e promo (regra dela)
                postaveis.append({
                    "titulo": r.get("titulo_loja") or p["nome"],
                    "preco": r["preco"],
                    "preco_de": r.get("preco_de") or ultimo,
                    "link_original": oferta["link"],
                    "oferta_ml": oferta,
                    "referencia_preco": loja,
                    "marketplace": "mercado livre",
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
        linhas = ["\U0001f4cb Postaveis da rodada das %s (Zaffari/Panvel):" % slot, ""]
        for p in postaveis:
            link = p.get("link_original")
            if not link:
                continue  # nunca emitir item sem link (regra dela)
            de = " (de R$%.2f)" % p["preco_de"] if p.get("preco_de") else ""
            linhas.append("- %s: R$%.2f%s [%s]\n  %s" % (p["titulo"][:80], p["preco"], de, p["marketplace"], link))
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
