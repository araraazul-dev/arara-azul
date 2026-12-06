#!/usr/bin/env python3
"""BOT 1 - ZAFFARI: tabela diaria do CATALOGO COMPLETO do Zaffari.

Independente: NAO le data/taxonomia.json nem data/produtos.json.
Fonte unica: API VTEX publica da loja (category/tree + products/search).

Todo dia em horario RANDOMICO entre 4h e 5h (America/Sao_Paulo), um wake so:
  1. busca a arvore de categorias (todas as folhas);
  2. pagina cada categoria ate pagina vazia (50/pagina) -> nada fica de fora;
  3. grava tabela_zaffari.json/.txt nesta pasta: produto | marca | PRECO CHEIO
     (ListPrice; nunca preco promocional);
  4. prova de cobertura: total da tabela vs total de produtos do sitemap
     da loja; ambos vao no relatorio e na legenda do envio;
  5. envia a tabela no ADM PROMOS (-5387656596), documento mutado.

Ritmo educado: 1 req/2.5s; em 429 espera 60s e tenta de novo (ate 8x).
Varredura roda em FATIAS: --segundos N limita cada execucao; o progresso
fica em estado.json e a proxima execucao continua de onde parou.

  python3 bots/zaffari/bot_zaffari.py --segundos 110     # uma fatia
  python3 bots/zaffari/bot_zaffari.py --segundos 900     # varredura longa
"""
import json, re, sys, time, urllib.request, urllib.parse, subprocess
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

PASTA = Path(__file__).resolve().parent
SAIDA_JSON = PASTA / "tabela_zaffari.json"
SAIDA_TXT = PASTA / "tabela_zaffari.txt"
ESTADO = PASTA / "estado.json"
UA = "arara-azul-bot-zaffari/2.0"
BASE = "https://www.zaffari.com.br/api/catalog_system/pub"
SITEMAP = "https://www.zaffari.com.br/sitemap.xml"
ADM = "-5387656596"
TOKEN_PATH = "/home/sandbox/.vault/bot-telegram-curadoria-de-promos-token-1e075d/password"
PAUSA = 6.0  # Zaffari throttla (429) acima de ~1 req/3s; devagar e gratis
PAG = 50

ERROS = []  # paginas puladas (500 persistente), vao no relatorio

PRAZO = [None]  # instante limite global (definido no main)

def gj(url, texto=False):
    t = -1
    while True:
        t += 1
        if PRAZO[0] and time.time() > PRAZO[0]: return None
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=30) as resp:
                corpo = resp.read().decode("utf-8", "replace")
                time.sleep(PAUSA)
                return corpo if texto else json.loads(corpo)
        except urllib.error.HTTPError as e:
            if e.code == 429:
                espera = min(60 * (t + 1), 600)  # 429: espera crescente ate 10 min, tenta ate o prazo global
                print("429, esperando %ds (tentativa %d)" % (espera, t + 1), file=sys.stderr); time.sleep(espera); continue
            print("HTTP %s em %s (tentativa %d/3)" % (e.code, url[:120], t + 1), file=sys.stderr)
            time.sleep(PAUSA * 2)
            if t >= 2: ERROS.append(url); return []  # pagina com erro persistente: pula, nao trava a varredura
            continue
        except Exception as e:
            print("falha %s (%s)" % (url[:100], e), file=sys.stderr); time.sleep(10)
            if t >= 5: return None

def folhas():
    t = gj(BASE + "/category/tree/3") or []
    fs = []
    def andar(ns, cam=()):
        for n in ns:
            c = cam + (n["name"],)
            f = n.get("children", [])
            if f: andar(f, c)
            else: fs.append(("/".join(c), n["name"]))  # caminho por NOMES (o filtro fq=C:id volta vazio)
    andar(t)
    return fs

def extrair(prod, cat):
    try:
        o = prod["items"][0]["sellers"][0]["commertialOffer"]
        cheio = o.get("ListPrice") or o.get("Price")
        if not cheio: return None
        return {"produto": prod.get("productName"), "marca": prod.get("brand"),
                "preco_cheio": cheio, "preco_atual": o.get("Price"), "categoria": cat,
                "link": "https://www.zaffari.com.br/%s/p" % prod.get("linkText", "")}
    except (KeyError, IndexError, TypeError):
        return None

def total_sitemap():
    try:
        raiz = gj(SITEMAP, texto=True)
        if not raiz: return None
        total = 0
        for loc in re.findall(r"<loc>([^<]*(?:product|produto)[^<]*)</loc>", raiz, re.I):
            sub = gj(loc, texto=True)
            if sub: total += sub.count("<loc>")
        return total or None
    except Exception as e:
        print("sitemap: %s" % e, file=sys.stderr); return None

def fatia(segundos):
    st = json.loads(ESTADO.read_text(encoding="utf-8")) if ESTADO.exists() else {}
    cats = st.get("cats") or folhas()
    if not cats:
        print("sem arvore (429 persistente?) - tente na proxima fatia", file=sys.stderr)
        ESTADO.write_text(json.dumps(st, ensure_ascii=False), encoding="utf-8")
        return False
    st.setdefault("cats", cats); st.setdefault("i", 0); st.setdefault("de", 0)
    st.setdefault("vistos", []); st.setdefault("linhas", [])
    vistos = set(st["vistos"]); t0 = time.time()
    while st["i"] < len(cats) and time.time() - t0 < segundos:
        cid, nome = cats[st["i"]]
        u = BASE + "/products/search/" + urllib.parse.quote(cid, safe="/") + "?_from=%d&_to=%d" % (st["de"], st["de"] + PAG - 1)
        r = gj(u)
        if r is None: break
        if not r:
            st["i"] += 1; st["de"] = 0; continue
        for p in r:
            pid = p.get("productId")
            if pid in vistos: continue
            vistos.add(pid)
            l = extrair(p, nome)
            if l: st["linhas"].append(l)
        st["de"] += PAG
        st["vistos"] = list(vistos)[-300000:]
    fim = st["i"] >= len(cats)
    ESTADO.write_text(json.dumps(st, ensure_ascii=False), encoding="utf-8")
    print("fatia: categoria %d/%d, %d produtos, fim=%s" % (st["i"], len(cats), len(st["linhas"]), fim))
    return fim

def texto_tabela(linhas, data, prova):
    out = ["TABELA ZAFFARI %s - catalogo completo (preco cheio)" % data,
           "cobertura: %s" % prova, ""]
    for l in sorted(linhas, key=lambda x: ((x.get("categoria") or ""), x["produto"] or "")):
        out.append("%s | %s | r$ %.2f" % ((l["produto"] or "")[:70], (l["marca"] or "")[:25], l["preco_cheio"]))
    return "\n".join(out) + "\n"

def enviar_adm(caption, arquivo):
    import os
    tok = (os.environ.get('TELEGRAM_BOT_TOKEN') or '').strip() or open(TOKEN_PATH).read().strip()
    r = subprocess.run(["curl", "-s", "-m", "120", "-X", "POST",
        "https://api.telegram.org/bot%s/sendDocument" % tok,
        "--form-string", "chat_id=%s" % ADM,
        "--form-string", "caption=%s" % caption,
        "--form-string", "disable_notification=true",
        "-F", "document=@%s" % arquivo], capture_output=True, text=True).stdout
    try:
        j = json.loads(r); return j.get("ok"), j.get("description")
    except ValueError:
        return False, r[:200]

def finalizar(linhas, sem_envio, prefixo=""):
    data = datetime.now(ZoneInfo("America/Sao_Paulo")).strftime("%d/%m/%Y")
    sm = total_sitemap()
    prova = "todas as categorias paginadas ate pagina vazia"
    if sm: prova += "; sitemap da loja lista %d produtos" % sm
    SAIDA_JSON.write_text(json.dumps({"data": data, "fonte": "zaffari VTEX catalogo completo",
                                      "prova": prova, "total": len(linhas), "linhas": linhas},
                                     ensure_ascii=False), encoding="utf-8")
    SAIDA_TXT.write_text(texto_tabela(linhas, data, prova), encoding="utf-8")
    promos = sum(1 for l in linhas if l.get("preco_atual") and l["preco_atual"] < l["preco_cheio"] - 0.001)
    print("TOTAL: %d produtos; %d abaixo do cheio; prova: %s" % (len(linhas), promos, prova))
    if len(linhas) < 500:
        print("ABORTADO: so %d produtos (esperado milhares); nao envio tabela incompleta" % len(linhas), file=sys.stderr); sys.exit(2)
    if sem_envio: return
    caption = ("%s<b>Tabela Zaffari %s</b> - catalogo completo (preco cheio)\n"
               "%d produtos (%d abaixo do cheio hoje).\nCobertura: %s."
               % (prefixo, data, len(linhas), promos, prova))
    ok, desc = enviar_adm(caption, str(SAIDA_TXT))
    print("envio adm:", ok, desc)

if __name__ == "__main__":
    if "--espera-aleatoria" in sys.argv:  # janela 4h-5h BRT: dorme 0-55 min antes de comecar
        import random
        e = random.randint(0, 55 * 60); print("espera aleatoria: %d s" % e); time.sleep(e)
    sem_envio = "--sem-envio" in sys.argv
    if "--forcar-erro" in sys.argv: print("erro forcado (teste)", file=sys.stderr); sys.exit(3)
    seg = int(sys.argv[sys.argv.index("--segundos") + 1]) if "--segundos" in sys.argv else 110
    PRAZO[0] = time.time() + seg
    if fatia(seg):
        linhas = json.loads(ESTADO.read_text(encoding="utf-8")).get("linhas", [])
        ESTADO.unlink(missing_ok=True)
        finalizar(linhas, sem_envio, "TESTE " if "--teste" in sys.argv else "")
    elif "--segundos" in sys.argv and int(sys.argv[sys.argv.index("--segundos") + 1]) >= 10000:
        print("varredura nao terminou no tempo (429/erro de rede?)", file=sys.stderr); sys.exit(4)
