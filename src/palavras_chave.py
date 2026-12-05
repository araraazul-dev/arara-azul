#!/usr/bin/env python3
"""Notificacoes por palavra-chave, 100% no GitHub Actions.

Le os updates do bot pela API do Telegram (sem navegador, sem login),
procura as palavras configuradas em config.json -> palavras_chave e avisa
no grupo, mutado. Estado (offset) fica em data/palavras_estado.json e e
commitado pelo workflow, igual aos outros estados.

Variaveis de ambiente:
  PALAVRAS_BOT_TOKEN  token do bot que recebe os updates (se vazio, usa
                      TELEGRAM_BOT_TOKEN)
  TELEGRAM_BOT_TOKEN  token padrao do repo
  TELEGRAM_CHAT_ID    grupo que recebe os avisos
"""
import json
import os
import re
import sys
import time
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG_PATH = os.path.join(ROOT, "config.json")
STATE_PATH = os.path.join(ROOT, "data", "palavras_estado.json")

UA = "Mozilla/5.0 (X11; Linux x86_64) arara-azul/palavras-chave"

BOT_TOKEN = (os.environ.get("PALAVRAS_BOT_TOKEN", "").strip()
             or os.environ.get("TELEGRAM_BOT_TOKEN", "").strip())
CHAT_AVISO = os.environ.get("TELEGRAM_CHAT_ID", "").strip()


def load_json(path, default):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default


def api(token, method, payload):
    req = urllib.request.Request(
        "https://api.telegram.org/bot%s/%s" % (token, method),
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8", "replace"))


def avisar(texto):
    if not (BOT_TOKEN and CHAT_AVISO):
        print("dry run:", texto)
        return True
    try:
        api(BOT_TOKEN, "sendMessage", {
            "chat_id": CHAT_AVISO,
            "text": texto,
            "disable_web_page_preview": True,
            "disable_notification": True,  # mutado sempre
        })
        return True
    except Exception as e:
        print("aviso falhou:", e, file=sys.stderr)
        return False


def main():
    cfg = load_json(CONFIG_PATH, {}).get("palavras_chave", {})
    if not cfg.get("ativado", False):
        print("palavras_chave desativado no config")
        return
    palavras = [p.lower() for p in cfg.get("palavras", []) if p]
    if not palavras:
        print("sem palavras configuradas")
        return
    if not BOT_TOKEN:
        print("sem token (PALAVRAS_BOT_TOKEN/TELEGRAM_BOT_TOKEN)", file=sys.stderr)
        return

    state = load_json(STATE_PATH, {"offset": 0})
    offset = int(state.get("offset", 0))

    updates = api(BOT_TOKEN, "getUpdates",
                  {"offset": offset, "timeout": 0, "limit": 100}).get("result", [])
    enviados = 0
    for up in updates:
        offset = max(offset, up["update_id"] + 1)
        msg = up.get("message") or up.get("channel_post") or {}
        texto = (msg.get("text") or msg.get("caption") or "").lower()
        if not texto:
            continue
        titulo_chat = ((msg.get("chat") or {}).get("title")
                       or (msg.get("chat") or {}).get("username") or "chat")
        for p in palavras:
            if re.search(r"\b%s\b" % re.escape(p), texto):
                trecho = re.sub(r"\s+", " ", msg.get("text") or msg.get("caption") or "")[:160]
                if avisar("palavra-chave \"%s\" em %s: %s" % (p, titulo_chat, trecho)):
                    enviados += 1
                    time.sleep(1)
                break

    os.makedirs(os.path.dirname(STATE_PATH), exist_ok=True)
    with open(STATE_PATH, "w", encoding="utf-8") as f:
        json.dump({"offset": offset}, f)
    print("updates: %d | avisos: %d" % (len(updates), enviados))


if __name__ == "__main__":
    main()
