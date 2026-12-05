#!/usr/bin/env python3
"""Lembretes do operador (regra dela, 05/12): turnos sorteados + imagens.

Tres lembretes de turno por dia, em minuto sorteado dentro de cada janela
do config (5-6h = promos da madrugada, 11-12h = promos da manha, 17-18h =
promos da tarde, fuso America/Sao_Paulo). Cada lembrete nomeia o turno.

Alem deles, um lembrete de imagens a cada N minutos (padrao 15, config
lembretes.imagens): chamar pra gerar imagens e manter o banco de imagens
(src/banco_imagens.py) — o recorte certo entra no banco e se reutiliza.

Sorteio unico por dia persistido em data/lembretes.json; se o Actions
atrasar, o lembrete sai na primeira execucao depois do minuto (atraso,
nunca perda). Tudo mutado (regra dela). Mesmo esquema de secrets do
anterior: LEMBRETES_BOT_TOKEN/LEMBRETES_CHAT_ID tem prioridade sobre
TELEGRAM_BOT_TOKEN/TELEGRAM_CHAT_ID; sem secret, dry-run.
"""



import json
import os
import random
import sys
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "config.json"
ESTADO = ROOT / "data" / "lembretes.json"
UA = "arara-azul-lembretes/1.0"


def hhmm_para_min(s):
    h, m = s.split(":")
    return int(h) * 60 + int(m)


def min_para_hhmm(m):
    return "%02d:%02d" % (m // 60, m % 60)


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
            body = json.loads(resp.read().decode("utf-8", "replace"))
            return bool(body.get("ok")), (body.get("result") or {}).get("message_id")
    except urllib.error.HTTPError as e:
        print("Telegram recusou:", e.code, e.read()[:300], file=sys.stderr)
    except Exception as e:
        print("Telegram falhou:", e, file=sys.stderr)
    return False, None


def main():
    cfg = json.loads(CONFIG.read_text(encoding="utf-8")).get("lembretes", {})
    if not cfg.get("ativado", True):
        print("lembretes desativados no config.json")
        return

    tz = ZoneInfo(cfg.get("timezone", "America/Sao_Paulo"))
    agora = datetime.now(tz)
    hoje = agora.date().isoformat()
    agora_min = agora.hour * 60 + agora.minute

    estado = {}
    if ESTADO.exists():
        try:
            estado = json.loads(ESTADO.read_text(encoding="utf-8"))
        except Exception:
            estado = {}

    precisa_salvar = False
    if estado.get("data") != hoje:
        # sorteio unico do dia: um minuto aleatorio dentro de cada janela
        sorteio = random.SystemRandom()
        estado = {"data": hoje, "janelas": []}
        for j in cfg.get("janelas", []):
            ini, fim = hhmm_para_min(j["inicio"]), hhmm_para_min(j["fim"])
            sorteado = sorteio.randint(ini, fim - 1)
            estado["janelas"].append({
                "inicio": j["inicio"], "fim": j["fim"],
                "turno": j.get("turno", ""),
                "minuto_sorteado": min_para_hhmm(sorteado),
                "enviado": False,
            })
        precisa_salvar = True
        print("sorteio de hoje (%s):" % hoje,
              ", ".join(w["minuto_sorteado"] for w in estado["janelas"]))

    token = (os.environ.get("LEMBRETES_BOT_TOKEN", "").strip()
             or os.environ.get("TELEGRAM_BOT_TOKEN", "").strip())
    chat_id = (os.environ.get("LEMBRETES_CHAT_ID", "").strip()
               or os.environ.get("TELEGRAM_CHAT_ID", "").strip())
    dry_run = not (token and chat_id)

    turnos = cfg.get("turnos", {})
    for w in estado.get("janelas", []):
        if w.get("enviado"):
            continue
        if agora_min < hhmm_para_min(w["minuto_sorteado"]):
            continue
        texto = turnos.get(w.get("turno", ""), cfg.get("mensagem", "")).strip()
        if not texto:
            print("mensagem vazia pro turno %s; nada a enviar" % w.get("turno"))
            continue
        if dry_run:
            print("[dry-run] enviaria o lembrete das %s (sem token/chat_id)"
                  % w["minuto_sorteado"])
            continue
        ok, mid = send_telegram(token, chat_id, texto)
        print("lembrete das %s -> ok=%s message_id=%s"
              % (w["minuto_sorteado"], ok, mid))
        if ok:
            w["enviado"] = True
            w["message_id"] = mid
            precisa_salvar = True

    # lembrete de imagens a cada N minutos (banco de imagens)
    img = cfg.get("imagens", {})
    if img.get("ativado", False):
        a_cada = int(img.get("a_cada_min", 15))
        ultimo = estado.get("ultimo_lembrete_imagem")
        agora_iso = agora.isoformat()
        manda_img = False
        if not ultimo:
            manda_img = True
        else:
            try:
                delta = agora - datetime.fromisoformat(ultimo)
                manda_img = delta.total_seconds() >= a_cada * 60
            except Exception:
                manda_img = True
        if manda_img:
            texto_img = img.get("mensagem", "").strip()
            if dry_run:
                print("[dry-run] enviaria o lembrete de imagens")
            elif texto_img:
                ok, mid = send_telegram(token, chat_id, texto_img)
                print("lembrete de imagens -> ok=%s message_id=%s" % (ok, mid))
                if ok:
                    estado["ultimo_lembrete_imagem"] = agora_iso
                    precisa_salvar = True

    if precisa_salvar:
        ESTADO.parent.mkdir(parents=True, exist_ok=True)
        ESTADO.write_text(json.dumps(estado, ensure_ascii=False, indent=2) + "\n",
                          encoding="utf-8")
        print("estado salvo em data/lembretes.json")


if __name__ == "__main__":
    main()
