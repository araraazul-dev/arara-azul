#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Radar de promos da Maite.

Le as paginas publicas dos canais de promo no Telegram (t.me/s/<canal>),
deduplica, faz a verificacao mecanica definida no MANUAL.md e posta as
promos novas com veredito no grupo privado dela, via bot proprio.

Roda de graca no GitHub Actions (ver .github/workflows/curadoria.yml).
So usa biblioteca padrao do Python. Nao guarda nenhum segredo no codigo:
o token do bot e o id do grupo chegam por variaveis de ambiente
(TELEGRAM_BOT_TOKEN e TELEGRAM_CHAT_ID, configuradas como Secrets).

Rodando local para teste:  CURADORIA_DRY_RUN=1 python3 src/curadoria.py
"""

import unicodedata
import html
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG_PATH = os.path.join(ROOT, "config.json")
STATE_PATH = os.path.join(ROOT, "data", "seen.json")
POSTED_PATH = os.path.join(ROOT, "data", "posted.json")
LOJAS_PATH = os.path.join(ROOT, "data", "lojas.json")

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0 Safari/537.36")

BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID", "").strip()
ADM_CHAT = "-5387656596"  # reprovados e avisos vao so pro adm, nunca pro grupo de posts (67848790)
DRY_RUN = os.environ.get("CURADORIA_DRY_RUN", "").strip() == "1" or not (BOT_TOKEN and CHAT_ID)


# ---------------------------------------------------------------- util http

def _acesso_amazon_ok():
    """Regra dela (07/12, 74232342): Amazon so 1 vez a cada 30 min, em lote (janela de 3 min),
    e para em bloqueio. Estado em data/acesso_limite.json."""
    import time as _t
    p = os.path.join(ROOT, "data", "acesso_limite.json")
    try:
        st = json.load(open(p))
    except Exception:
        st = {}
    agora = _t.time()
    a = st.get("amazon", {})
    if a.get("bloqueado_ate", 0) > agora:
        return False
    ini = a.get("inicio", 0)
    if agora - ini < 180:
        return True            # ainda no mesmo lote
    if agora - ini >= 1800:
        st["amazon"] = {"inicio": agora}
        try:
            json.dump(st, open(p, "w"))
        except Exception:
            pass
        return True
    return False


def amazon_bloqueou():
    import time as _t
    p = os.path.join(ROOT, "data", "acesso_limite.json")
    try:
        st = json.load(open(p))
    except Exception:
        st = {}
    st["amazon"] = {"inicio": st.get("amazon", {}).get("inicio", 0), "bloqueado_ate": _t.time() + 1800}
    try:
        json.dump(st, open(p, "w"))
    except Exception:
        pass


def fetch(url, method="GET", timeout=15, max_redirects=5):
    """Baixa uma URL seguindo redirects. Retorna (url_final, status, corpo_texto)."""
    # regra dela (07/12, 74230382): NAO abrir/consultar o Mercado Livre em loop. Nenhum request
    # automatico a mercadolivre/mercadolibre/meli.la; o item segue so com os dados do post.
    if re.search(r"mercadoli(vre|bre)\.com|meli\.la", url or "", re.I):
        return url, 0, ""
    if re.search(r"amazon\.com\.br|amzn\.|amzlink\.to|amazn\.pro|link\.amazon", url or "", re.I):
        if not _acesso_amazon_ok():
            return url, 0, ""
    current = url
    for _ in range(max_redirects + 1):
        req = urllib.request.Request(current, method=method,
                                     headers={"User-Agent": UA,
                                              "Accept-Language": "pt-BR,pt;q=0.9"})
        try:
            opener = urllib.request.build_opener(NoRedirect())
            with opener.open(req, timeout=timeout) as resp:
                body = b""
                if method == "GET":
                    body = resp.read(1600000)
                return current, resp.status, body.decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            if e.code in (301, 302, 303, 307, 308) and e.headers.get("Location"):
                current = urllib.parse.urljoin(current, e.headers["Location"])
                continue
            return current, e.code, ""
        except Exception:
            return current, 0, ""
    return current, 0, ""


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


# ------------------------------------------------------------- t.me/s parse

def parse_channel_page(page_html, channel):
    """Extrai posts da pagina publica t.me/s/<canal>.

    Retorna lista de dicts: id (ex. 'canal/123'), url do post, data ISO,
    texto limpo, lista de links (hrefs + urls no texto).
    """
    posts = []
    marks = [m.start() for m in re.finditer(r'data-post="', page_html)]
    for i, start in enumerate(marks):
        end = marks[i + 1] if i + 1 < len(marks) else len(page_html)
        block = page_html[start:end]

        m = re.search(r'data-post="([^"]+)"', block)
        post_ref = m.group(1) if m else None
        if not post_ref:
            continue

        m = re.search(r'<time[^>]*datetime="([^"]+)"', block)
        when = m.group(1) if m else ""

        text = ""
        raw_text = ""
        m = re.search(r'js-message_text[^>]*>(.*?)</div>', block, re.S)
        if m:
            raw_text = m.group(1)
        if raw_text:
            t = re.sub(r'<br\s*/?>', '\n', raw_text)
            t = re.sub(r'<[^>]+>', '', t)
            text = html.unescape(t).strip()

        links = re.findall(r'href="([^"]+)"', block)
        links += re.findall(r'https?://[^\s<>"\']+', text)
        clean_links = []
        for link in links:
            link = html.unescape(link)
            host = re.sub(r'^https?://', '', link).split('/')[0].lower()
            if any(skip in host for skip in ("t.me", "telegram.me", "telegram.org",
                                             "tg://", "instagram.com", "youtu",
                                             "clubekotas.com.br")):
                continue
            if link not in clean_links:
                clean_links.append(link)

        posts.append({
            "ref": post_ref,
            "url": "https://t.me/" + post_ref,
            "when": when,
            "text": text,
            "links": clean_links,
        })
    return posts


# ------------------------------------------------------------------ precos

MONEY = re.compile(r'R\$\s*(\d{1,3}(?:\.\d{3})*,\d{2}|\d+,\d{2}|\d+)')


NUM = r'(\d{1,3}(?:\.\d{3})+(?:,\d{1,2})?|\d+,\d{1,2}|\d+)'


def to_float(s):
    """Converte numero brasileiro: '2.849' -> 2849, '93,41' -> 93.41, '1.234,56'."""
    try:
        if "," in s:
            return float(s.replace(".", "").replace(",", "."))
        if re.fullmatch(r'\d{1,3}(\.\d{3})+', s):
            return float(s.replace(".", ""))
        return float(s)
    except ValueError:
        return None


def extract_prices(text):
    """Acha 'de X por Y' nos formatos dos canais. Retorna (de, por, pct)."""
    low = text.lower()

    m = re.search(r'de\s*:?\s*(?:r\$\s*)?' + NUM + r'\s*(?:\||\n|\s)+por\s*:?\s*(?:r\$\s*)?' + NUM,
                  low, re.S)
    if not m:
        m = re.search(r'por\s*:?\s*(?:r\$\s*)?' + NUM, low)
        if m:
            por = to_float(m.group(1))
            amounts = [to_float(x) for x in MONEY.findall(text)]
            amounts = [a for a in amounts if a is not None]
            de = max(amounts) if amounts else None
            if de is not None and por is not None and de > por:
                pct = round((1 - por / de) * 100, 1)
                return de, por, pct
            return de, por, None
        return None, None, None

    de = to_float(m.group(1))
    por = to_float(m.group(2))
    if de and por and de > 0:
        pct = round((1 - por / de) * 100, 1)
        return de, por, pct
    return de, por, None


def canonical_url(page, fallback):
    """URL limpa do produto (sem tracking), pra etapa seguinte gerar o link
    de afiliado dela. Prioriza canonical/og:url da pagina."""
    # Mercado Livre: a pagina /social/ carrega o anuncio real; o primeiro
    # link /p/ ou /up/ da pagina e o produto principal (validado em amostras)
    if "mercadolivre" in host_of(fallback):
        m = re.search(r'https?://(?:www\.)?mercadolivre\.com\.br/[^"\'\\\s&]{5,160}?/(?:p|up)/MLBU?\d+', page)
        if m:
            return m.group(0)
    for pat in (r'<link rel="canonical" href="([^"]+)"',
                r'property="og:url" content="([^"]+)"',
                r'content="([^"]+)" property="og:url"'):
        m = re.search(pat, page)
        if m and m.group(1).startswith("http"):
            url = m.group(1)
            break
    else:
        url = fallback
    # tira query de tracking, mantendo o caminho do produto
    base = url.split('#')[0]
    if re.search(r'/(dp|gp/product)/[A-Z0-9]{10}', base):
        m = re.search(r'(https?://[^?]+?/(?:dp|gp/product)/[A-Z0-9]{10})', base)
        return m.group(1)
    if '?' in base and any(k in base for k in ('matt_', 'utm_', 'ascsubtag', 'linkId', 'ref=')):
        base = base.split('?')[0]
    return base


def page_original_price(page):
    """Preco 'antes' do anuncio (riscado) na pagina: original_price do JSON do ML ou priceBefore."""
    vals = []
    for m in re.finditer(r'"(?:original_price|originalPrice|priceBefore|price_before)"\s*:\s*"?([\d.]+)"?', page):
        v = to_float(m.group(1))
        if v and v > 1:
            vals.append(v)
    return max(vals) if vals else None


def page_price(page):
    """Tenta achar o preco atual na pagina do produto (JSON-LD ou meta tags)."""
    for m in re.finditer(r'"price"\s*:\s*"?([\d.]+)"?', page):
        v = to_float(m.group(1))
        if v and v > 1:
            return v
    m = re.search(r'property="(?:product:price:amount|og:price:amount)"\s*content="([\d.]+)"', page)
    if m:
        return to_float(m.group(1))
    m = re.search(r'content="([\d.]+)"\s*property="(?:product:price:amount|og:price:amount)"', page)
    if m:
        return to_float(m.group(1))
    return None


# ----------------------------------------------------------------- veredito

def host_of(url):
    h = re.sub(r'^https?://', '', url).split('/')[0].lower().replace("www.", "")
    return h.split('?')[0].split('#')[0]


def classify_host(host, cfg):
    for group in cfg.get("anchor_domains", {}).values():
        if any(host == d or host.endswith("." + d) for d in group):
            return "anchor"
    if any(host == d or host.endswith("." + d) for d in cfg.get("marketplace_domains", [])):
        return "marketplace"
    if any(host == d or host.endswith("." + d) for d in cfg.get("known_store_domains", [])):
        return "store"
    return "unknown"


def _linha_produto(texto):
    """Os posts dos canais comecam com uma CHAMADA em maiusculas ("PRA VOCE QUE...");
    o nome do produto e a linha seguinte. Bug de 07/12: a chamada virava a busca de preco
    (outros sites/Google) e o 'de' nunca era achado."""
    linhas = [l.strip() for l in texto.split("\n") if l.strip()]
    def lixo(l):
        return bool(re.match(r"^(https?://|[\U0001F4B5\U0001F39F\U0001F517\U0001F449\U0001F525\u2705\U0001F6D2])", l)) or re.match(r"^(de|por|cupom)\b", l, re.I)
    cand = [l for l in linhas if not lixo(l)]
    if not cand:
        return linhas[0] if linhas else ""
    letras = [c for c in cand[0] if c.isalpha()]
    chamada = bool(letras) and sum(c.isupper() for c in letras) / len(letras) > 0.6
    if chamada and len(cand) > 1:
        return cand[1]
    return cand[0]


def nome_produto(post, page):
    """Nome identificavel do produto (regra dela, 05/12: nunca titulo vago).
    Prefere o og:title da pagina da loja; senao limpa a primeira linha do post."""
    if page:
        m = re.search(r'<meta[^>]+property=["\']og:title["\'][^>]+content=["\']([^"\']+)', page)
        if not m:
            m = re.search(r'<title[^>]*>([^<]+)</title>', page)
        if m:
            nome = re.sub(r"\s+", " ", m.group(1)).strip()
            nome = re.sub(r"\s*[|\-–—]\s*(mercado livre|amazon|magalu|magazine luiza|shopee|shein).*$",
                          "", nome, flags=re.I).strip()
            if len(nome) >= 8:
                return nome[:80]
    primeira = _linha_produto(post["text"]) if post["text"] else ""
    primeira = re.sub(r"[#@]\S+", "", primeira)
    primeira = re.sub(r"[\U0001F300-\U0001FAFF\u2600-\u27BF\u2B00-\u2BFF\uFE0F]", "", primeira)
    primeira = re.sub(r"\s+", " ", primeira).strip(" -–—|")
    return (primeira[:80] or "(sem nome)")


_PROMO_WORDS = {"promocao", "promoção", "oferta", "desconto", "cupom", "frete", "gratis",
                "grátis", "apenas", "somente", "imperdivel", "imperdível", "corre", "hoje"}


def query_busca(nome):
    """Marca + modelo primeiro (regra dela, 05/12: WAP e famosa, procura
    direito). Tira palavra de promo e fica com os primeiros 6 termos."""
    import unicodedata
    tokens = []
    for t in re.split(r"\s+", nome or ""):
        limpo = re.sub(r"[^\w\-]", "", t, flags=re.UNICODE)
        if not limpo:
            continue
        norm = unicodedata.normalize("NFKD", limpo).encode("ascii", "ignore").decode()
        if norm.lower() in _PROMO_WORDS or len(norm) < 2:
            continue
        tokens.append(norm)
        if len(tokens) >= 6:
            break
    return " ".join(tokens)


def _precos_da_pagina(page):
    precos = []
    for m in re.finditer(r'"(?:price|bestPrice|salePrice|currentPrice)"\s*:\s*"?([\d.,]+)', page):
        try:
            v = float(m.group(1).replace(",", ""))
        except ValueError:
            continue
        if 1 <= v <= 200000:
            precos.append(v)
    return precos


def outros_sites_faixa(nome):
    """Faixa de preco do produto em outros sites (regra dela, 05/12: o bot
    avalia, ela nao pergunta). Fontes publicas sem login: Mercado Livre,
    Buscape e Magalu. Retorna (min, max) entre o 1o e o 3o quartil, ou None."""
    q = query_busca(nome)
    if not q:
        return None
    # Causa do "sem preco de comparacao" (07/12): ML devolve so casca JS (sem preco),
    # Magalu da 403 e o Buscape devolve 0 resultado quando a busca tem 6 termos. Agora
    # tenta consultas cada vez mais curtas no Buscape ate achar >=3 precos.
    try:
        import google_preco as _gp
        fg = _gp.google_faixa(nome, q)
        if fg:
            return fg
    except Exception:
        pass
    toks = q.split()
    toks_core = [t for t in toks if not re.fullmatch(r"\d+|kit|conjunto|jogo|pecas?|pcs", t.lower())] or toks
    consultas = []
    for base in (toks, toks_core):
        for n in (len(base), 4, 3, 2):
            c_ = " ".join(base[:n])
            if c_ and c_ not in consultas:
                consultas.append(c_)
    precos = []
    for c_ in consultas:
        slug = re.sub(r"[^a-z0-9]+", "-", c_.lower()).strip("-")[:60]
        for url in ("https://www.buscape.com.br/search?q=" + urllib.parse.quote(c_),
                    "https://lista.mercadolivre.com.br/" + slug):
            try:
                _, st, page = fetch(url)
                if st == 200 and page:
                    precos += _precos_da_pagina(page)
            except Exception:
                continue
        if len(precos) >= 3:
            break
    if len(precos) < 3:
        return None
    precos.sort()
    med = precos[len(precos) // 2]
    sane = [p for p in precos if 0.3 * med <= p <= 3 * med]
    if len(sane) < 3:
        return None
    q1 = sane[len(sane) // 4]
    q3 = sane[(3 * len(sane)) // 4]
    return (q1, q3)


def signature(final_url, text, por):
    """Assinatura pra deduplicar a mesma promo postada por varios canais.
    Produto (host+caminho da url) + preco. O texto do canal nao entra: cada
    canal escreve de um jeito e o duplicado escapava (regra dela, 05/12)."""
    host = host_of(final_url)
    path = re.sub(r'^https?://[^/]+', '', final_url).split('?')[0].rstrip('/')
    price_key = ("%.2f" % por) if por else "?"
    return "|".join([host, path[:80], price_key])


def seller_check(page, host, cfg):
    """Regra dela (05/12): loja oficial aprova instantaneo; vendedor terceiro
    precisa de vendas + reputacao + comentarios. Retorna (nivel, evidencias):
    nivel = oficial | forte | fraco | desconhecido."""
    ev = []
    if not page:
        return "desconhecido", ev

    min_sales = int(cfg.get("min_seller_sales", 1000))
    min_rating = float(cfg.get("min_seller_rating", 4.0))
    min_reviews = int(cfg.get("min_seller_reviews", 50))

    if "mercadolivre" in host:
        if re.search(r'Loja [Oo]ficial', page) or '"official_store_id":' in page:
            return "oficial", ["loja oficial no Mercado Livre"]
        vendas = 0
        m = re.search(r'\+?([\d.,]+)\s*(mil)?\s*vendidos', page)
        if m:
            vendas = int((to_float(m.group(1)) or 0) * (1000 if m.group(2) else 1))
        for m2 in re.finditer(r'"sales":(\d+)', page):
            vendas = max(vendas, int(m2.group(1)))
        if vendas:
            ev.append("%d vendidos no anuncio" % vendas)
        m = re.search(r'"ratingValue"\s*:\s*"?([\d.,]+)', page)
        nota = float(m.group(1).replace(",", ".")) if m else None
        if nota:
            ev.append("nota %.1f" % nota)
        if re.search(r'MercadoL[ií]der', page):
            ev.append("MercadoLider")
        if vendas >= min_sales and (nota is None or nota >= min_rating):
            return "forte", ev
        if ev:
            return "fraco", ev
        return "desconhecido", ev

    if "amazon" in host:
        if re.search(r'Vendido[^<]{0,60}Amazon', page) or re.search(r'Vendido e entregue por\s*(?:<[^>]*>\s*)*Amazon', page):
            return "oficial", ["vendido pela Amazon"]
        m = re.search(r'([\d][.,]\d) de 5 estrelas', page)
        nota = float(m.group(1).replace(",", ".")) if m else None
        if nota:
            ev.append("nota %.1f" % nota)
        m = re.search(r'"reviewCount"\s*:\s*"?([\d.]+)', page)
        reviews = int(float(m.group(1))) if m else None
        if reviews:
            ev.append("%d avaliacoes" % reviews)
        if re.search(r'/stores/', page):
            ev.append("tem loja da marca na Amazon")
        if nota is not None and nota >= min_rating and (reviews or 0) >= min_reviews:
            return "forte", ev
        if (nota is not None and nota < min_rating) or (reviews is not None and reviews < min_reviews):
            return "fraco", ev
        return "desconhecido", ev

    if "shopee" in host:
        m = re.search(r'([\d][.,]\d)\s*de 5', page)
        if m:
            ev.append("nota %s" % m.group(1))
        if re.search(r'[Ll]oja [Oo]ficial|Shopee Mall', page):
            return "oficial", ["loja oficial na Shopee"]
        return ("fraco" if ev else "desconhecido"), ev

    return "desconhecido", ev


def verify(post, cfg):
    """Verificacao mecanica do MANUAL.md. Retorna (status, motivos, detalhes).

    status: 'ok' | 'reprovado' (regra 7: sem veredito de duvida)
    """
    motivos = []
    det = {}

    low = post["text"].lower()
    for kw in cfg.get("excluded_keywords", []):
        if kw in low:
            return "reprovado", ["fora do perfil do grupo (palavra: %s)" % kw], det

    if not post["links"]:
        return "reprovado", ["sem link de loja no post"], det

    link = post["links"][0]
    final_url, status, page = fetch(link)
    det["link"] = link
    det["final_url"] = final_url
    det["produto_url"] = canonical_url(page, final_url) if page else final_url
    afiliado = magalu_afiliado(det["produto_url"])
    if afiliado:
        det["produto_url"] = afiliado
        motivos.append("link do magalu convertido pra loja dela no magazine voce")
    det["nome"] = nome_produto(post, page)

    host = host_of(final_url)
    eh_amazon = "amazon" in host or "amzn" in host

    nao_abriu = False
    if status != 200:
        if eh_amazon and status in (429, 503):
            amazon_bloqueou()   # throttling/captcha: para por 30 min, sem insistir
        if eh_amazon:
            # regra dela (05/12): a Amazon bloqueia robo; quando nao da pra
            # conferir vendedor/avaliacao, posta mesmo assim
            motivos.append("amazon nao abre pra robo (HTTP %s): posta mesmo assim, regra da operadora"
                           % (status or "sem resposta"))
            page = ""
        elif status in (404, 410):
            return "reprovado", ["link nao abre (HTTP %s): anuncio saiu do ar" % status], det
        else:
            # regra dela (07/12): nao conseguir abrir o link NAO reprova; segue com os
            # dados do post e das outras checagens (tabelas, historico, outros sites)
            motivos.append("link nao abriu pra robo (HTTP %s): segue com os dados do post" % (status or "sem resposta"))
            page = ""
            nao_abriu = True
    else:
        motivos.append("link abre")
    kind = classify_host(host, cfg)
    det["host"] = host
    det["host_kind"] = kind

    path_final = re.sub(r'^https?://[^/?#]+', '', final_url).split('?')[0]
    if len(path_final) < 2 and re.search(r'/[dp/]', link.replace('https://', '').replace('http://', '')):
        motivos.append("link resolveu pra home da loja (promo pode ter saido do ar)")

    # regra dela (05/12): loja oficial aprova instantaneo; vendedor terceiro
    # precisa de vendas + reputacao + comentarios. Duvida so no ambiguo.
    vendedor = "ok"
    if kind == "anchor":
        motivos.append("loja ancora da nossa base (%s): vendedor oficial" % host)
    elif kind == "store":
        motivos.append("loja oficial/conhecida (%s): aprovado instantaneo" % host)
    elif kind == "marketplace":
        motivos.append("marketplace (%s)" % host)
        nivel, evid = seller_check(page, host, cfg)
        det["vendedor"] = nivel
        det["evidencias"] = evid
        if nivel == "oficial":
            motivos.append("VENDEDOR: %s (aprova instantaneo)" % "; ".join(evid))
        elif nivel == "forte":
            motivos.append("VENDEDOR forte: %s" % "; ".join(evid))
        elif nivel == "fraco":
            motivos.append("vendedor fraco: %s" % "; ".join(evid))
            vendedor = "fraco"
        elif eh_amazon or nao_abriu:
            motivos.append("amazon sem como conferir vendedor: posta mesmo assim, regra da operadora")
        else:
            # regra dela (05/12): anuncio sem comentarios pra validar = descarta
            return "reprovado", motivos + ["sem comentario descarta"], det
    else:
        motivos.append("loja fora da base conhecida (%s)" % host)
        vendedor = "duvida"

    topico = topico_sugerido(post["text"], cfg)
    det["topico"] = topico
    if topico == "moda" and "shein" not in host:
        # 68488783/68500067: alem da Shein, roupa de marca famosa ou de reputacao
        # (lista = referencia, nao fechada); marca desconhecida/duvidosa reprova
        txt = unicodedata.normalize("NFKD", (post["text"] or "").lower()).encode("ascii", "ignore").decode()
        marca = next((m for m in cfg.get("marcas_famosas_roupa", [])
                      if re.search(r"(?<![a-z0-9])%s(?![a-z0-9])" % re.escape(m), txt)), None)
        if marca:
            motivos.append("roupa de marca famosa: %s" % marca)
        elif det.get("vendedor") in ("oficial", "forte"):
            motivos.append("roupa de loja de reputacao (%s)" % det.get("vendedor"))
        else:
            return "reprovado", motivos + ["roupa de marca desconhecida ou duvidosa (so Shein ou marca famosa)"], det

    de, por, pct = extract_prices(post["text"])
    det["de"], det["por"], det["pct"] = de, por, pct
    # regra dela (67442137, 67853442): o desconto SEMPRE e calculado contra a referencia:
    # a mais alta CONFIAVEL entre o "de" do post, o "antes" do anuncio na pagina, o preco
    # cheio das tabelas (Zaffari/Panvel/Sephora), o historico ja postado (cronico) e a faixa em outros sites (5a fonte).
    import cronico as _cr
    nome_ref = nome_produto(post, page)
    por_ref = por if por else (page_price(page) if page else None)
    cands_ref = []
    fx = None
    if de and por and de > por:
        cands_ref.append((de, "post"))
    if page:
        po = page_original_price(page)
        if po and por_ref and po > por_ref:
            cands_ref.append((po, "anuncio"))
    if por_ref:
        ach = _cr.cronico(nome_ref, por_ref)
        if ach:
            cands_ref.append((ach[0], "cronico:%s" % ach[1]))
        h = _cr.historico(nome_ref, por_ref)
        if h:
            cands_ref.append((h, "historico"))
        # 5a fonte (regra dela, 68101381): "outros sites" (ML/Buscape/Magalu): o piso da faixa
        # tipica (1o quartil) e referencia valida de desconto; so conta se for maior que o preco
        try:
            fx = outros_sites_faixa(nome_ref)
        except Exception as _e:
            fx = None
            det["outros_sites_erro"] = str(_e)[:80]
        if fx and fx[0] > por_ref:
            cands_ref.append((fx[0], "outros sites R$%.0f-%.0f" % fx))
    if cands_ref:
        de, fonte = max(cands_ref)
        por = por_ref
        pct = round((1 - por / de) * 100, 1)
        det["de"], det["por"], det["pct"] = de, por, pct
        det["de_fonte"] = fonte
        if pct <= float(cfg.get("min_discount_pct", 0)):
            return "reprovado", motivos + ["sem queda real sobre a referencia (%.1f%%)" % pct], det
        motivos.append("queda de %.1f%% (de R$%.2f por R$%.2f, referencia: %s)" % (pct, de, por, fonte))
        preco_ok = True
    else:
        # esgotadas as referencias: nao ha como provar desconto. Nao vai pro grupo, so registro.
        if fx:
            motivos.append("desconto nao calculado: preco R$%.2f nao esta abaixo de nenhuma referencia (outros sites R$%.0f-%.0f, sem 'de' no post/anuncio/tabelas/historico)" % ((por_ref or 0), fx[0], fx[1]))
        else:
            motivos.append("desconto nao calculado no post: sem referencia (post, anuncio, tabelas, historico, outros sites)")
        pct = None
        preco_ok = None

    if page:
        atual = page_price(page)
        det["preco_na_pagina"] = atual
        if atual is not None and por is not None:
            if abs(atual - por) / por <= 0.05:
                motivos.append("preco na pagina confere com o post (R$%.2f)" % atual)
            elif atual > por * 1.05:
                # regra dela (05/12): divergencia nao segura o post; posta com
                # o preco do canal e registra a causa (cupom/condicao especial)
                motivos.append("preco na pagina diverge do post (R$%.2f vs R$%.2f): posta com o preco do canal, causa registrada"
                               % (atual, por))
            else:
                motivos.append("preco na pagina abaixo do post (R$%.2f): melhor ainda" % atual)
    else:
        motivos.append("nao consegui reler o preco na pagina da loja")

    if vendedor == "fraco":
        return "reprovado", motivos, det
    # regra 7 (05/12): sem "olho humano"/duvida. Decide AUTO-POST ou
    # REJEITADO pela regra mais provavel. Loja fora da base sem validacao
    # possivel ou desconto nao calculado = REJEITADO.
    if vendedor == "duvida" and "magazinevoce" in host and not (pct is None or preco_ok is False):
        vendedor = "ok"  # loja afiliada dela
    if vendedor == "duvida":
        # regra dela (07/12): reprova so quando comprovadamente nao e promocao. Loja fora da
        # base com queda real calculada contra referencia segue aprovada (registro da causa).
        if pct is not None and preco_ok is not False and pct >= 10:
            motivos.append("loja fora da base, mas queda real de %.1f%% contra a referencia: aprovada" % pct)
        else:
            return "reprovado", motivos + ["loja fora da base conhecida e sem queda real comprovada: descarta"], det
    if pct is None or preco_ok is False:
        # regra dela (07/12, 74156051): reprova so quando comprovadamente nao e promocao.
        # Falta de referencia nao reprova: segue aprovado SEM "de" (de_fonte=sem_referencia);
        # quem posta so publica com de/por real (checa Google antes), nunca inventa.
        if det.get("outros_sites_erro") is None and fx and por_ref and fx[0] <= por_ref * 0.97:
            return "reprovado", motivos + ["preco acima da faixa de outros sites: nao e promocao"], det
        det["de_fonte"] = "sem_referencia"
        return "ok", motivos + ["sem referencia de preco: aprovado sem 'de' (nao reprova); postar so com de real"], det
    return "ok", motivos, det


# ----------------------------------------------------------------- telegram

def send_telegram(text, chat=None):
    """Retorna (ok, message_id)."""
    if DRY_RUN:
        print("---- mensagem (dry run) ----")
        print(text)
        return True, None
    api = "https://api.telegram.org/bot%s/sendMessage" % BOT_TOKEN
    payload = json.dumps({
        "chat_id": chat or CHAT_ID,
        "text": text,
        "disable_web_page_preview": False,
        "disable_notification": True,   # regra dela: tudo no grupo chega mutado
    }).encode("utf-8")
    req = urllib.request.Request(api, data=payload,
                                 headers={"Content-Type": "application/json",
                                          "User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            body = json.loads(resp.read().decode("utf-8", "replace"))
            mid = (body.get("result") or {}).get("message_id")
            return resp.status == 200, mid
    except urllib.error.HTTPError as e:
        print("Telegram recusou:", e.code, e.read()[:300], file=sys.stderr)
        return False, None
    except Exception as e:
        print("Telegram falhou:", e, file=sys.stderr)
        return False, None


def explica(motivos, det):
    """Justificativa em portugues simples para o reprovado (68508438): sem jargao."""
    m = " ".join(str(x) for x in (motivos or [])[-3:]).lower()
    por = det.get("por")
    pr = ("R$ %.2f" % por).replace(".", ",") if por else "o preco"
    r = re.search(r"outros sites r\$(\d+)-(\d+)", m)
    if "nao esta abaixo de nenhuma" in m:
        if r:
            return "%s nao e menor que o preco em outros sites (R$ %s a R$ %s)" % (pr, r.group(1), r.group(2))
        return "%s nao e menor que as referencias achadas, entao nao ha desconto real" % pr
    if det.get("outros_sites_erro"):
        return "sem preco de comparacao: a consulta a outros sites falhou, so post/anuncio/historico foram conferidos"
    if "sem referencia" in m or "desconto nao calculado" in m:
        return "sem preco de comparacao no post, anuncio, tabelas, historico ou outros sites"
    if "sem queda real" in m:
        return "o preco nao caiu em relacao ao preco anterior"
    if "vendedor fraco" in m:
        return "vendedor com avaliacao fraca"
    if "loja fora da base" in m:
        return "loja desconhecida, nao deu para confirmar"
    if "sem comentario" in m:
        return "anuncio sem avaliacoes de compradores"
    if "marca desconhecida" in m:
        return "roupa de marca desconhecida ou duvidosa"
    if "fora do perfil" in m:
        return "produto fora do perfil do grupo"
    if "sem link de loja" in m:
        return "o post nao tem link de loja"
    if "recusou a leitura" in m:
        return "a loja nao deixou conferir o preco"
    return None


def format_message(post, status, motivos, det):
    """Uma linha so por item (regra dela, 05/12): produto identificavel,
    motivo, de/por e faixa em outros sites. Sem cabecalho, sem link.
    Ex: 'reprovado: kappa run, vendedor fraco | de R$96 por R$48 | outros sites: R$75-90'."""
    nome = (det.get("nome") or nome_produto(post, "")).lower() or "(sem nome)"
    motivo = re.sub(r"\s+", " ", motivos[-1]).strip() if motivos else "sem motivo registrado"
    motivo = re.sub(r"\(?-?\d+(?:[.,]\d+)?\s*%\)?", "", motivo)  # % nunca vai em texto postado
    motivo = re.sub(r"\s+", " ", motivo)[:70].rstrip(" .,;")
    motivo = explica(motivos, det) or motivo
    partes = ["%s: %s, %s" % (status, nome, motivo)]
    de, por = det.get("de"), det.get("por")
    if de and por:
        partes.append("de R$%.2f por R$%.2f" % (de, por))
    elif por:
        partes.append("por R$%.2f" % por)
    faixa = outros_sites_faixa(nome)
    if faixa:
        partes.append("outros sites: R$%.0f-%.0f" % faixa)
    else:
        partes.append("outros sites: nao achei")
    return " | ".join(partes)


# --------------------------------------------------------------------- main

def magalu_afiliado(url):
    """Regra dela (05/12): promo do Magalu entra nos posts com o link da loja
    dela no Magazine Voce. O caminho do produto se mantem, so troca o host."""
    m = re.match(r'^https?://(?:www\.)?(?:magazineluiza|magalu)\.com\.br(/.*)?$', url or "")
    if not m:
        return None
    return "https://www.magazinevoce.com.br/onsapintada" + (m.group(1) or "/")


def marketplace_of(host):
    if "mercadolivre" in host:
        return "ml"
    if "amazon" in host:
        return "amazon"
    if "shopee" in host:
        return "shopee"
    return "outro"


def topico_sugerido(texto, cfg):
    low = texto.lower()
    if "lola from rio" in low or "lola cosmetics" in low or "eudora" in low or ("kit" in low and any(k in low for k in ("shampoo","condicionador","máscara capilar","mascara capilar","tratamento capilar"))):
        return "farmacia"  # regra dela: Lola from Rio e farmacia
    for topico, kws in cfg.get("topic_keywords", {}).items():
        for kw in kws:
            if kw in low:
                return topico
    return "general"


def load_json(path, default):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default


def record_loja(lojas, det, status):
    """Acumula por loja (host do link) o que as checagens mostram: quantas
    vezes, quantas com queda real contra o 'de', queda media e vendedor oficial.
    Base da tabela de lojas candidatas a programa de afiliado."""
    host = det.get("host")
    if not host:
        return
    h = lojas.setdefault(host, {"checagens": 0, "com_queda": 0, "soma_queda_pct": 0.0,
                                "oficial": 0, "reprovadas": 0, "primeira": "", "ultima": ""})
    agora = datetime.now(timezone.utc).isoformat()
    h["checagens"] += 1
    h["primeira"] = h["primeira"] or agora
    h["ultima"] = agora
    if det.get("pct") and det["pct"] > 0:
        h["com_queda"] += 1
        h["soma_queda_pct"] = round(h["soma_queda_pct"] + det["pct"], 2)
    if det.get("host_kind") in ("anchor", "store") or det.get("vendedor") == "oficial":
        h["oficial"] += 1
    if status == "reprovado":
        h["reprovadas"] += 1


URGENTES_PATH = os.path.join(ROOT, "data", "urgentes.json")
PALAVRAS_URGENTES = ["ultimas unidades", "ultimas pecas", "ultimos itens", "erro de preco", "ultima unidade"]


def eh_urgente(texto, por, de, desconto_min=60.0):
    """Erro de preco / ultimas unidades: funcao do curadoria (68370893)."""
    t = unicodedata.normalize("NFKD", (texto or "").lower()).encode("ascii", "ignore").decode()
    for p in PALAVRAS_URGENTES:
        if p in t:
            return "ultimas unidades / erro de preco"
    try:
        if de and por and float(de) > 0 and (float(de) - float(por)) / float(de) * 100 >= desconto_min:
            return "diferenca absurda de preco"
    except Exception:
        pass
    return None


# ------------------------------------------------- reprovados: log + resumo por slot
REPROV_LOG = os.path.join(ROOT, "data", "reprovados_log.jsonl")
REPROV_RESUMO = os.path.join(ROOT, "data", "reprovados_resumo.json")


def _categoria_motivo(motivos):
    t = " ".join(str(m) for m in motivos).lower()
    if "loja fora da base" in t:
        return "loja fora da base"
    if "sem referencia" in t or "desconto nao calculado" in t:
        return "sem de/por"
    if "queda" in t or "acima da faixa" in t:
        return "sem queda real"
    if "link nao abre" in t:
        return "link fora do ar"
    if "roupa" in t:
        return "roupa marca duvidosa"
    if "vendedor" in t:
        return "vendedor"
    if "fora do perfil" in t or "sem link" in t:
        return "fora do perfil"
    return "outro"


def registrar_reprovado(post, motivos, det):
    if DRY_RUN:
        return
    linha = {"ts": datetime.now(timezone.utc).isoformat(),
             "titulo": (post["text"].split("\n")[0][:120] if post.get("text") else ""),
             "fonte": post.get("url"), "cat": _categoria_motivo(motivos),
             "motivo": [str(m)[:120] for m in motivos][-2:]}
    with open(REPROV_LOG, "a", encoding="utf-8") as f:
        f.write(json.dumps(linha, ensure_ascii=False) + "\n")


def _slot_brt(dt):
    b = dt.timestamp() - 3 * 3600
    from datetime import datetime as _d
    x = _d.utcfromtimestamp(b)
    return "%s %02d:%02d" % (x.strftime("%d/%m"), x.hour, 0 if x.minute < 30 else 30)


def resumo_reprovados_por_slot():
    """1 mensagem por slot de 30 min no adm: contagem por motivo (nunca 1 por item)."""
    est = load_json(REPROV_RESUMO, {"slot": "", "cont": {}})
    agora = _slot_brt(datetime.now(timezone.utc))
    # acumula o que entrou no log desde o ultimo run
    novo = {}
    ate = est.get("lido_ate", 0)
    try:
        with open(REPROV_LOG, encoding="utf-8") as f:
            f.seek(ate)
            for ln in f:
                try:
                    c = json.loads(ln).get("cat", "outro")
                except Exception:
                    continue
                novo[c] = novo.get(c, 0) + 1
            est["lido_ate"] = f.tell()
    except FileNotFoundError:
        pass
    for c, n in novo.items():
        est["cont"][c] = est["cont"].get(c, 0) + n
    if est.get("slot") and est["slot"] != agora and est["cont"]:
        tot = sum(est["cont"].values())
        linhas = ["reprovados %s: %d" % (est["slot"], tot)] + [
            "%s: %d" % (c, n) for c, n in sorted(est["cont"].items(), key=lambda x: -x[1])]
        send_telegram("\n".join(linhas), chat=ADM_CHAT)
        est["cont"] = {}
    est["slot"] = agora
    with open(REPROV_RESUMO, "w", encoding="utf-8") as f:
        json.dump(est, f, ensure_ascii=False, indent=1)


def main():
    cfg = load_json(CONFIG_PATH, {})
    state = load_json(STATE_PATH, {"posts": {}, "sigs": {}, "bootstrap_done": False})
    posts_seen = state.setdefault("posts", {})
    sigs_seen = state.setdefault("sigs", {})
    bootstrap_done = state.get("bootstrap_done", False)

    max_send = int(cfg.get("max_posts_per_run", 15))
    queue = []

    # leitura dos canais agora e do ESPIAO (src/espiao.py); aqui so valida
    FILA_PATH = os.path.join(ROOT, "data", "espiao_fila.json")
    for post in load_json(FILA_PATH, []):
        if post["ref"] in posts_seen:
            continue
        posts_seen[post["ref"]] = datetime.now(timezone.utc).isoformat()
        if post.get("links"):
            queue.append((post["when"], post))
    if not DRY_RUN:
        with open(FILA_PATH, "w", encoding="utf-8") as f:
            f.write("[]")

    posted = load_json(POSTED_PATH, [])
    lojas = load_json(LOJAS_PATH, {})

    if not bootstrap_done:
        state["bootstrap_done"] = True
        print("primeiro run: %d posts antigos marcados como vistos, nada postado."
              % len(posts_seen))
    else:
        queue.sort(key=lambda x: x[0])
        sent = 0
        for _, post in queue:
            if sent >= max_send:
                break
            status, motivos, det = verify(post, cfg)
            record_loja(lojas, det, status)
            sig = signature(det.get("final_url") or (post["links"][0] if post["links"] else ""),
                            post["text"], det.get("por"))
            if sig in sigs_seen:
                print("duplicada de outro canal, pulando:", post["url"])
                continue
            sigs_seen[sig] = datetime.now(timezone.utc).isoformat()
            message_id = None
            print("veredito %s | %s | fonte_ref=%s | %s" % (status, post["url"], det.get("de_fonte"), "; ".join(str(m)[:90] for m in motivos[-2:])))
            if status != "ok":
                # regra dela (05/12): o que passa nao vai pro grupo dela, so
                # reprovado sobe (uma linha); o aprovado so registra
                # 67865093: ela quer ver o que nao foi postado e o motivo, inclusive sem referencia
                # regra dela (07/12): reprovado NAO manda mensagem por item. Vai pro log
                # no repo (data/reprovados_log.jsonl) e entra no resumo por slot.
                registrar_reprovado(post, motivos, det)
                sent += 1
            urg = eh_urgente(post["text"], det.get("por"), det.get("de")) if status == "ok" else None
            if urg and not DRY_RUN:
                lst = load_json(URGENTES_PATH, {"itens": []})
                lst["itens"].append({"ts": datetime.now(timezone.utc).isoformat(), "motivo": urg,
                                     "titulo": post["text"].split("\n")[0][:200] if post["text"] else "",
                                     "preco": det.get("por"), "preco_de": det.get("de"),
                                     "link_original": det.get("produto_url") or det.get("final_url"),
                                     "marketplace": marketplace_of(det.get("host", "")), "fonte": post["url"]})
                lst["itens"] = lst["itens"][-100:]
                with open(URGENTES_PATH, "w", encoding="utf-8") as f:
                    json.dump(lst, f, ensure_ascii=False, indent=1)
                print("URGENTE:", urg, post["url"])
            if not DRY_RUN:
                posted.append({
                    "ts": datetime.now(timezone.utc).isoformat(),
                    "message_id": message_id,
                    "titulo": post["text"].split("\n")[0][:200] if post["text"] else "",
                    "texto_original": post["text"][:2000],
                    "preco": det.get("por"),
                    "preco_de": det.get("de"),
                    "link_original": det.get("produto_url") or det.get("final_url")
                                     or (post["links"][0] if post["links"] else ""),
                    "marketplace": marketplace_of(det.get("host", "")),
                    "veredito": status,
                    "motivos": [str(m)[:160] for m in motivos][-4:],
                    "de_fonte": det.get("de_fonte"),
                    "topico_sugerido": det.get("topico") or topico_sugerido(post["text"], cfg),
                    "fonte": post["url"],
                })
        print("novos posts avaliados: %d | enviados: %d" % (len(queue), sent))
    if not DRY_RUN:
        resumo_reprovados_por_slot()

    with open(POSTED_PATH, "w", encoding="utf-8") as f:
        json.dump(posted[-2000:], f, ensure_ascii=False, indent=1)
    with open(LOJAS_PATH, "w", encoding="utf-8") as f:
        json.dump(lojas, f, ensure_ascii=False, indent=1, sort_keys=True)

    # limpeza: guarda no maximo 60 dias de historico
    cutoff = time.time() - 60 * 24 * 3600
    for store in (posts_seen, sigs_seen):
        for key in [k for k, v in store.items()
                    if _iso_to_ts(v) and _iso_to_ts(v) < cutoff]:
            del store[key]

    os.makedirs(os.path.dirname(STATE_PATH), exist_ok=True)
    with open(STATE_PATH, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=1)


def _iso_to_ts(s):
    try:
        return datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp()
    except Exception:
        return None


if __name__ == "__main__":
    main()
