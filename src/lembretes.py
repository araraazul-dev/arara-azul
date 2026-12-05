#!/usr/bin/env python3
"""Lembretes 3x ao dia em minuto aleatorio dentro de janelas fixas.

Uma vez por dia (fuso America/Sao_Paulo) sorteia um minuto dentro de cada
janela configurada em config.json ("lembretes"). A cada execucao do GitHub
Actions, envia pelo bot os lembretes cujo minuto sorteado ja chegou e que
ainda nao foram enviados hoje. Se o Actions atrasar, o lembrete sai na
primeira execucao depois do minuto sorteado (atraso, nunca perda).

Dois cenarios de bot, sem mexer no codigo:
  - mesmo bot das promos: nao precisa criar nada novo, o script usa os
    secrets TELEGRAM_BOT_TOKEN e TELEGRAM_CHAT_ID;
  - segundo bot so pros lembretes: cria os secrets LEMBRETES_BOT_TOKEN e
    LEMBRETES_CHAT_ID no repositorio, que ai eles tem prioridade.

Sem token/chat_id configurado o script roda em dry-run: sorteia e registra
o que enviaria, mas NAO marca como enviado (quando o secret for criado, os
lembretes do dia ainda saem).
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
UA = "radar-promos-lembretes/1.0"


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

    texto = cfg.get("mensagem", "").strip()
    for w in estado.get("janelas", []):
        if w.get("enviado"):
            continue
        if agora_min < hhmm_para_min(w["minuto_sorteado"]):
            continue
        if not texto:
            print("mensagem vazia no config.json; nada a enviar")
            break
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

    if precisa_salvar:
        ESTADO.parent.mkdir(parents=True, exist_ok=True)
        ESTADO.write_text(json.dumps(estado, ensure_ascii=False, indent=2) + "\n",
                          encoding="utf-8")
        print("estado salvo em data/lembretes.json")


if __name__ == "__main__":
    main()
