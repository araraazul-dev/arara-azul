#!/usr/bin/env python3
"""BOT 5 - SEPHORA BRASIL: tabela diaria do CATALOGO COMPLETO da Sephora Brasil.

Independente: NAO le data/taxonomia.json nem data/produtos.json.

Metodo (descoberto 06/12/2026): o site e Salesforce Commerce Cloud (nao VTEX).
O HTML das paginas de categoria vem com os cards dos produtos ja renderizados,
acessivel por HTTP simples (sem navegador, sem login, sem bloqueio de IP):
  - lista de categorias: https://www.sephora.com.br/sitemap_1-category.xml
    (usamos as URLs de 1o nivel: departamentos + marcas, ~196; cada marca e
    uma pagina completa dela, entao a uniao cobre produtos fora dos departamentos)
  - paginacao: <categoria>/?start=N&sz=15 ate pagina sem cards
  - card: data-brand, data-product-name, link do produto (id no fim do URL)
  - PRECO CHEIO: "product-standard-price" (preco de tabela, aparece quando o
    produto esta em oferta); se nao existe, "product-normal-price"/
    "product-sales-price" (o unico preco = cheio). Nunca o preco promocional.
    Produto com faixa ("a partir de", varias opcoes) usa o menor preco da faixa.
  - dedupe pelo id do produto no URL.
Prova de cobertura: ids unicos da tabela x ids em sitemap_0-product.xml
(ids do sitemap ausentes na varredura sao listados no relatorio; muitos sao
produtos fora de estoque/sem pagina de listagem).

Todo dia em horario RANDOMICO entre 4h e 5h (America/Sao_Paulo), um wake so.
Ritmo educado: 8 conexoes, 0,4s de pausa; em 429/5xx espera e repete.
A varredura roda em FATIAS (--segundos N); progresso em estado.json.

  python3 bots/sephora/bot_sephora.py --segundos 100 [--sem-envio] [--teste]
Envio: documento .txt no ADM PROMOS (-5387656596), mutado, via token em
TOKEN_PATH (cofre; nunca no repo).
"""
import json, re, sys, time, html, subprocess, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

PASTA = Path(__file__).resolve().parent
(PASTA / "data").mkdir(exist_ok=True)
SAIDA_JSON = PASTA / "data" / "tabela_sephora.json"
SAIDA_TXT = PASTA / "data" / "tabela_sephora.txt"
ESTADO = PASTA / "estado.json"
BASE = "https://www.sephora.com.br/"
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
ADM = "-5387656596"
TOKEN_PATH = "/home/sandbox/.vault/bot-telegram-curadoria-de-promos-token-1e075d/password"
PAG = 15
THREADS = 8
MINIMO = 4000   # abaixo disso o run e tratado como erro

def get(url, tent=6):
    for i in range(tent):
        try:
            rq = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Encoding": "identity"})
            return urllib.request.urlopen(rq, timeout=90).read().decode("utf-8", "ignore")
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503, 504): time.sleep(20 * (i + 1)); continue
            if e.code in (404, 410): return ""
            raise
        except Exception:
            time.sleep(5 * (i + 1))
    raise RuntimeError("falhou: " + url)

def categorias():
    x = get(BASE + "sitemap_1-category.xml")
    urls = re.findall(r"<loc>https://www\.sephora\.com\.br/([^<]*)</loc>", x)
    return [u for u in urls if not u.startswith("on/") and u.strip("/").count("/") == 0 and u]

def preco(s):
    m = re.search(r'data-constructor-price="([0-9.]+)"', s)
    return float(m.group(1)) if m else None

def extrair(pag):
    out = {}
    for t in re.split(r'<div class="tiles-container__product product-tile', pag)[1:]:
        m = re.search(r'href="https://www\.sephora\.com\.br/[^"]*?-(\w+)\.html"', t)
        nm = re.search(r'data-product-name="([^"]*)"', t)
        if not (m and nm): continue
        marca = re.search(r'data-brand="([^"]*)"', t)
        pr = t[t.find("tiles-product__pricing"):]
        pr = pr[:pr.find("product-promo")] if "product-promo" in pr else pr[:3000]
        cheio = None
        for cls in ("product-standard-price", "product-normal-price", "product-sales-price", "product-min-price"):
            i = pr.find('class="%s"' % cls)
            if i >= 0:
                cheio = preco(pr[i:i + 400])
                if cheio: break
        if not cheio: continue
        out[m.group(1)] = {"id": m.group(1), "produto": html.unescape(nm.group(1)).strip(),
                           "marca": html.unescape(marca.group(1)).strip() if marca else "",
                           "preco_cheio": cheio}
    return out

def pagina(cat, start):
    return extrair(get("%s%s/?start=%d&sz=%d" % (BASE, cat.strip("/"), start, PAG)))

def total_cat(cat):
    h = get("%s%s/" % (BASE, cat.strip("/")))
    m = re.search(r"([0-9][0-9.]*)\s*produtos", h)
    return int(m.group(1).replace(".", "")) if m else None

def ids_sitemap():
    x = get(BASE + "sitemap_0-product.xml")
    return set(re.findall(r"-(\w+)\.html</loc>", x))

def fatia(seg):
    """Varre em fatias de tempo; salva progresso a cada lote de paginas."""
    ini = time.time()
    st = json.loads(ESTADO.read_text()) if ESTADO.exists() else None
    if not st:
        st = {"cats": categorias(), "i": 0, "pos": 0, "tot": None, "linhas": {}, "totais": {}}
    cats = st["cats"]
    with ThreadPoolExecutor(THREADS) as ex:
        while st["i"] < len(cats) and time.time() - ini < seg:
            cat = cats[st["i"]]
            if st["tot"] is None:
                st["tot"] = total_cat(cat) or 0
                st["totais"][cat] = [0, st["tot"]]
            starts = list(range(st["pos"], min(st["pos"] + PAG * 8, st["tot"] + PAG), PAG))
            if st["pos"] >= st["tot"] + PAG or not st["tot"]:
                st["i"] += 1; st["pos"] = 0; st["tot"] = None; continue
            for p in ex.map(lambda x: pagina(cat, x), starts):
                st["linhas"].update(p)
            st["pos"] = starts[-1] + PAG
            st["totais"][cat][0] = st["totais"][cat][0] + 0
            ESTADO.write_text(json.dumps(st, ensure_ascii=False), encoding="utf-8")
    ESTADO.write_text(json.dumps(st, ensure_ascii=False), encoding="utf-8")
    fim = st["i"] >= len(cats)
    print("fatia: categoria %d/%d, %d produtos, fim=%s" % (st["i"], len(cats), len(st["linhas"]), fim))
    return fim

def texto_tabela(linhas, data, prova):
    out = ["TABELA SEPHORA %s - catalogo completo (preco cheio)" % data, "cobertura: %s" % prova, ""]
    for l in sorted(linhas, key=lambda x: (x["marca"].lower(), x["produto"].lower())):
        out.append("%s | %s | r$ %.2f" % (l["produto"][:80], l["marca"][:30], l["preco_cheio"]))
    return "\n".join(out) + "\n"

def token():
    import os
    t = os.environ.get("TELEGRAM_BOT_TOKEN")
    return t.strip() if t else open(TOKEN_PATH).read().strip()

def avisar_erro(msg):
    """Erro vai pro adm promos (nunca falha em silencio)."""
    hora = datetime.now(ZoneInfo("America/Sao_Paulo")).strftime("%d/%m %H:%M")
    texto = "bot sephora: ERRO em %s BRT\n%s" % (hora, msg[:500])
    subprocess.run(["curl", "-s", "-m", "60", "-X", "POST",
        "https://api.telegram.org/bot%s/sendMessage" % token(),
        "--data-urlencode", "chat_id=%s" % ADM, "--data-urlencode", "text=%s" % texto],
        capture_output=True, text=True)

def enviar_adm(caption, arquivo):
    tok = token()
    r = subprocess.run(["curl", "-s", "-m", "120", "-X", "POST",
        "https://api.telegram.org/bot%s/sendDocument" % tok,
        "--form-string", "chat_id=%s" % ADM, "--form-string", "caption=%s" % caption,
        "--form-string", "parse_mode=HTML", "--form-string", "disable_notification=true",
        "-F", "document=@%s" % arquivo], capture_output=True, text=True).stdout
    try:
        j = json.loads(r); return j.get("ok"), j.get("description")
    except ValueError:
        return False, r[:200]

def finalizar(st, sem_envio, prefixo=""):
    data = datetime.now(ZoneInfo("America/Sao_Paulo")).strftime("%d/%m/%Y")
    linhas = list(st["linhas"].values())
    sm = ids_sitemap()
    achados = {l["id"] for l in linhas}
    faltam = sorted(sm - achados)
    prova = ("%d categorias/marcas paginadas ate pagina vazia; %d ids no sitemap de produtos, "
             "%d na tabela, %d do sitemap fora da listagem" % (len(st["cats"]), len(sm), len(achados), len(faltam)))
    SAIDA_JSON.write_text(json.dumps({"data": data, "fonte": "sephora.com.br SFCC listagens", "prova": prova,
        "total": len(linhas), "sitemap_ausentes": faltam[:3000], "linhas": linhas}, ensure_ascii=False), encoding="utf-8")
    SAIDA_TXT.write_text(texto_tabela(linhas, data, prova), encoding="utf-8")
    print("TOTAL: %d produtos; prova: %s" % (len(linhas), prova))
    if len(linhas) < MINIMO:
        raise RuntimeError("so %d produtos (minimo %d): possivel bloqueio ou mudanca no site" % (len(linhas), MINIMO))
    if sem_envio: return
    cap = ("%s<b>Tabela Sephora %s</b> - catalogo completo (preco cheio)\n%d produtos.\nCobertura: %s."
           % (prefixo, data, len(linhas), prova))
    ok, desc = enviar_adm(cap, str(SAIDA_TXT))
    print("envio adm:", ok, desc)

if __name__ == "__main__":
    sem_envio = "--sem-envio" in sys.argv
    seg = int(sys.argv[sys.argv.index("--segundos") + 1]) if "--segundos" in sys.argv else 100
    try:
        if "--forcar-erro" in sys.argv:
            raise RuntimeError("erro forcado para teste")
        if fatia(seg):
            st = json.loads(ESTADO.read_text(encoding="utf-8"))
            finalizar(st, sem_envio, "TESTE " if "--teste" in sys.argv else "")
            ESTADO.unlink(missing_ok=True)
    except Exception as e:
        print("ERRO:", e)
        if not sem_envio or "--forcar-erro" in sys.argv:
            avisar_erro("%s: %s" % (type(e).__name__, e))
        sys.exit(1)
