#!/usr/bin/env python3
"""BOT PANVEL - monta e entrega a tabela diaria de precos cheios.

Entrada: um ou mais JSONs no formato do coletor.js
         ([{"c":cod,"n":nome,"b":marca,"p":preco,"l":link}, ...]).
Saida:  bots/panvel/data/tabela_panvel.json (deduplicada) e
        bots/panvel/data/tabela_panvel.csv (produto, marca, preco).
Se PANVEL_BOT_TOKEN e PANVEL_CHAT_ID estiverem no ambiente, envia o CSV
como documento + resumo no grupo do Telegram.

Uso: python3 monta_tabela.py itens0.json itens1.json ...
"""
import csv
import json
import os
import sys
import urllib.parse
import urllib.request
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

# regra dela (06/12): remedios nao entram na tabela. Criterio: o campo
# event.itemCategory1 do proprio site. "Medicamentos" cobre genericos,
# referencia, controlados e especiais; "Panvel Clinic" (vacinas e
# aplicacoes domiciliares) e servico, nao produto, e tambem fica fora.
EXCLUIR_CATEGORIAS = {"Medicamentos", "Panvel Clinic"}

PASTA = Path(__file__).resolve().parent
DADOS = PASTA / "data"


def main():
    itens = {}
    excluidos = 0
    for arg in sys.argv[1:]:
        for i in json.loads(Path(arg).read_text(encoding="utf-8")):
            if not (i.get("c") and i.get("p")):
                continue
            if i.get("e") in EXCLUIR_CATEGORIAS:
                excluidos += 1
                continue
            itens[i["c"]] = i  # deduplica por panvelCode
    linhas = sorted(itens.values(), key=lambda x: (x["n"] or "").lower())

    DADOS.mkdir(exist_ok=True)
    agora = datetime.now(ZoneInfo("America/Sao_Paulo"))
    (DADOS / "tabela_panvel.json").write_text(json.dumps({
        "atualizado_em": agora.isoformat(),
        "fonte": "panvel.com /api/v3/search (seller=Panvel)",
        "total": len(linhas),
        "excluidos_medicamentos": excluidos,
        "tabela": [{"produto": i["n"], "marca": i["b"], "preco": i["p"],
                    "link": i["l"]} for i in linhas],
    }, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    csv_path = DADOS / "tabela_panvel.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["produto", "marca", "preco"])
        for i in linhas:
            w.writerow([i["n"], i["b"], ("%.2f" % i["p"]).replace(".", ",")])

    print("tabela: %d produtos unicos, %d itens de medicamentos/servicos fora" % (len(linhas), excluidos))

    # regra dela (06/12): tabela pequena demais = coleta quebrada; falha
    # o run pra disparar o aviso de erro no grupo (passo if: failure())
    minimo = int(os.environ.get("PANVEL_MIN_PRODUTOS", "8000"))
    if len(linhas) < minimo:
        print("ERRO: tabela com %d produtos, abaixo do minimo %d" % (len(linhas), minimo))
        raise SystemExit(1)

    if os.environ.get("PANVEL_ENVIAR", "1").lower() in ("0", "false", "nao"):
        print("PANVEL_ENVIAR desligado: so gravou os arquivos")
        return

    token = os.environ.get("PANVEL_BOT_TOKEN")
    chat = os.environ.get("PANVEL_CHAT_ID")
    if not (token and chat):
        print("sem PANVEL_BOT_TOKEN/PANVEL_CHAT_ID: so gravou os arquivos")
        return

    def api(metodo, **campos):
        url = "https://api.telegram.org/bot%s/%s" % (token, metodo)
        req = urllib.request.Request(url, data=urllib.parse.urlencode(campos).encode())
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.loads(r.read().decode())

    # travas de seguranca: so posta se o bot for o @curadoriapromosonsabot
    # e o grupo for o adm promos
    me = api("getMe")
    usuario = ((me.get("result") or {}).get("username") or "").lower()
    if usuario != "curadoriapromosonsabot":
        raise SystemExit("bot errado: @%s (esperado @curadoriapromosonsabot)" % usuario)
    info = api("getChat", chat_id=chat)
    titulo = ((info.get("result") or {}).get("title") or "").lower()
    if "adm" not in titulo:
        raise SystemExit("grupo errado: %r (esperado adm promos)" % titulo)

    resumo = ("Tabela Panvel %s: %d produtos vendidos e entregues pela "
              "propria Panvel, sempre preco cheio, sem medicamentos. "
              "CSV completo anexo." % (
                  agora.strftime("%d/%m"), len(linhas)))
    # documento
    boundary = "----panveltabela"
    with csv_path.open("rb") as f:
        conteudo = f.read()
    partes = []
    for nome, valor in [("chat_id", chat), ("caption", resumo)]:
        partes.append(("--%s\r\nContent-Disposition: form-data; name=\"%s\"\r\n\r\n%s\r\n" % (boundary, nome, valor)).encode())
    partes.append(("--%s\r\nContent-Disposition: form-data; name=\"document\"; filename=\"tabela_panvel_%s.csv\"\r\nContent-Type: text/csv\r\n\r\n" % (boundary, agora.strftime("%Y%m%d"))).encode())
    partes.append(conteudo)
    partes.append(("\r\n--%s--\r\n" % boundary).encode())
    req = urllib.request.Request(
        "https://api.telegram.org/bot%s/sendDocument" % token,
        data=b"".join(partes),
        headers={"Content-Type": "multipart/form-data; boundary=%s" % boundary})
    with urllib.request.urlopen(req, timeout=60) as r:
        resp = json.loads(r.read().decode())
    print("telegram sendDocument ok:", resp.get("ok"))


if __name__ == "__main__":
    main()
