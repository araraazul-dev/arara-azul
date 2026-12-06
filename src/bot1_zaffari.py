#!/usr/bin/env python3
"""BOT 1 - ESPECIALISTA EM MERCADO: tabela diaria de produtos do ZAFFARI.

Todo dia em horario RANDOMICO entre 4h e 5h (America/Sao_Paulo):
  1. le data/produtos.json (produto e marca);
  2. busca cada item no catalogo VTEX publico do Zaffari;
  3. grava data/tabela_zaffari.json e .txt com produto, marca e PRECO CHEIO
     (ListPrice; nunca o preco promocional);
  4. envia a tabela no grupo ADM PROMOS (-5387656596) como documento, mutado,
     com resumo na legenda.

Rodada manual:  python3 src/bot1_zaffari.py [--limite N] [--sem-envio]
O agendamento (horario randomico) e externo: um wake com janela 4:00-4:55 BRT.
"""
import json, re, sys, time, urllib.parse, urllib.request, subprocess
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
PRODUTOS = ROOT / "data" / "produtos.json"
SAIDA_JSON = ROOT / "data" / "tabela_zaffari.json"
SAIDA_TXT = ROOT / "data" / "tabela_zaffari.txt"
UA = "arara-azul-bot1-zaffari/1.0"
API = "https://www.zaffari.com.br/api/catalog_system/pub/products/search/?ft={termo}"
ADM = "-5387656596"
TOKEN_PATH = "/home/sandbox/.vault/nspntdaibot-1d7263/password"

def limpar(termo):
    return re.sub(r"\s+", " ", re.sub(r"[^A-Za-zÀ-ÿ0-9 ]", " ", termo)).strip()

def buscar(termo, tentativas=2):
    u = API.format(termo=urllib.parse.quote(limpar(termo)))
    for t in range(tentativas):
        try:
            req = urllib.request.Request(u, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=20) as resp:
                return json.loads(resp.read().decode("utf-8", "replace"))
        except Exception as e:
            if t == tentativas - 1:
                print("falhou '%s': %s" % (termo, e), file=sys.stderr)
            time.sleep(1.5)
    return None

def montar(limite=None):
    itens = json.loads(PRODUTOS.read_text(encoding="utf-8"))
    if limite: itens = itens[:limite]
    linhas, achados = [], 0
    for it in itens:
        prod, marca = it.get("produto", ""), it.get("marca", "")
        r = buscar((prod + " " + marca).strip())
        if r:
            p = r[0]
            try:
                o = p["items"][0]["sellers"][0]["commertialOffer"]
                cheio = o.get("ListPrice") or o.get("Price")
                atual = o.get("Price")
                if cheio:
                    achados += 1
                    marca_loja = p.get("brand") or marca
                    aviso = ""
                    if marca and marca.lower() not in (marca_loja + " " + p.get("productName", "")).lower():
                        aviso = " (marca?)"
                    linhas.append({"produto": prod, "marca": marca_loja,
                                   "preco_cheio": cheio, "preco_atual": atual,
                                   "titulo_loja": p.get("productName"),
                                   "link": "https://www.zaffari.com.br/%s/p" % p.get("linkText", ""),
                                   "aviso": aviso})
            except (KeyError, IndexError, TypeError):
                pass
        time.sleep(0.2)
    return linhas, len(itens), achados

def texto_tabela(linhas, data):
    out = ["TABELA ZAFFARI %s (preco cheio)" % data, ""]
    for l in linhas:
        out.append("%s | %s | r$ %.2f%s" % (l["produto"][:60], l["marca"][:25], l["preco_cheio"], l["aviso"]))
    return "\n".join(out) + "\n"

def enviar_adm(caption, arquivo):
    tok = open(TOKEN_PATH).read().strip()
    r = subprocess.run(["curl", "-s", "-m", "60", "-X", "POST",
        "https://api.telegram.org/bot%s/sendDocument" % tok,
        "--form-string", "chat_id=%s" % ADM,
        "--form-string", "caption=%s" % caption,
        "--form-string", "parse_mode=HTML",
        "--form-string", "disable_notification=true",
        "-F", "document=@%s" % arquivo], capture_output=True, text=True).stdout
    try:
        j = json.loads(r); return j.get("ok"), j.get("description")
    except ValueError:
        return False, r[:200]

def main():
    limite = None; sem_envio = "--sem-envio" in sys.argv
    if "--limite" in sys.argv:
        limite = int(sys.argv[sys.argv.index("--limite") + 1])
    agora = datetime.now(ZoneInfo("America/Sao_Paulo"))
    data = agora.strftime("%d/%m/%Y")
    linhas, total, achados = montar(limite)
    SAIDA_JSON.write_text(json.dumps({"data": data, "fonte": "zaffari VTEX", "linhas": linhas},
                                     ensure_ascii=False, indent=1), encoding="utf-8")
    SAIDA_TXT.write_text(texto_tabela(linhas, data), encoding="utf-8")
    promos = sum(1 for l in linhas if l["preco_atual"] and l["preco_atual"] < l["preco_cheio"] - 0.001)
    print("cobertura: %d/%d encontrados; %d abaixo do preco cheio" % (achados, total, promos))
    if sem_envio: return
    caption = ("<b>Tabela Zaffari %s</b> (preco cheio)\n%d/%d produtos encontrados; %d abaixo do cheio hoje."
               % (data, achados, total, promos))
    if limite: caption = "TESTE " + caption
    ok, desc = enviar_adm(caption, str(SAIDA_TXT))
    print("envio adm:", ok, desc)

if __name__ == "__main__":
    main()
