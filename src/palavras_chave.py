#!/usr/bin/env python3
"""Bot de notificacoes da onsa, 100% no GitHub Actions.

Migracao do motor de notificacoes do @onsinhabot (repo onsabots, promo_agg/
notify_engine.py) pra ca. Cada pessoa escolhe na DM como quer receber:
  /onsaronrona  abre o menu
  /all          todos os posts novos dos grupos (inclusive silenciados)
  /hot          so ofertas: preco acima de R$10 e desconto > 30% sobre o
                valor de comparacao (tachado do post; sem tachado, o maior)
  /regular      ofertas no esquema do /hot, no maximo 5 por dia
  /single       a primeira oferta do dia, 1 por dia
  /recap        resumo semanal (modo registrado; resumo em construcao)
  /custom       a pessoa manda uma palavra-chave de produto e recebe todo
                post que a tiver, em qualquer modo, fora do limite diario
  /tirar <palavra>  cancela a palavra

Roda com o token do @onsinhabot (secret PALAVRAS_BOT_TOKEN). ATENCAO: so
UM consumidor de getUpdates por token; enquanto o bot do Render estiver
ligado com esse token, os dois competem. Ativar aqui = desligar o Render.

Inscricoes, contadores e offset persistem em data/palavras_estado.json,
commitado pelo workflow. Sem navegador, sem login: so a API do Telegram.
"""
import json
import os
import re
import sys
import time
import urllib.request
from datetime import datetime
from zoneinfo import ZoneInfo

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG_PATH = os.path.join(ROOT, "config.json")
STATE_PATH = os.path.join(ROOT, "data", "palavras_estado.json")

UA = "Mozilla/5.0 (X11; Linux x86_64) arara-azul/notificacoes"
TZ = ZoneInfo("America/Sao_Paulo")

BOT_TOKEN = (os.environ.get("PALAVRAS_BOT_TOKEN", "").strip()
             or os.environ.get("TELEGRAM_BOT_TOKEN", "").strip())

MAX_PALAVRAS_POR_PESSOA = 25

# textos aprovados (onsabots/promo_agg/bot_texts.py), verbatim
MENU = ('<b>/single</b> vc recebe uma <b>notificação por dia</b>\n'
        '<b>/regular</b> vc recebe <b>3~5 notificações por dia</b>\n'
        '<b>/hot</b> vc recebe as melhores ofertas, todos os produtos acima de r$10 com mais de 30% de desconto, em relação ao comércio local\n'
        '<b>/all</b> vc recebe <b>todas as notificações</b>, inclusive as de posts silenciados nos grupos\n'
        '<b>/recap</b> vc recebe nossos <b>resumos semanais</b>\n'
        '<b>/custom</b> vc escolhe um <b>produto</b> e recebe notificação quando ele aparecer')
_BODY = "\n\n".join(["para recebê-las, o telegram precisa ter autorização para te notificar:",
    "nas configurações do teu celular, certifica-te de que o telegram está autorizado a te enviar notificações.",
    "caso as notificações estejam desativadas pelo próprio telegram, clique em \"adicionar exceção\" e selecione nosso bot.",
    "não enviaremos mensagens indesejadas, spam, nada que você não tenha solicitado.",
    "🐆 obrigada pela confiança"])
_RESUMO_MODO = {"single": "<b>uma por dia</b>",
                "regular": "<b>3~5 por dia</b>",
                "hot": "<b>melhores ofertas, todos os produtos acima de r$10 com mais de 30% de desconto, em relação ao comércio local</b>",
                "all": "<b>todas</b>, inclusive as de posts silenciados",
                "recap": "só nossos <b>resumos semanais</b>"}
ASK_CUSTOM = 'digite a palavra chave do produto\n\nexemplo: shampoo\n\n🐆'
OK_CUSTOM = 'anotado! eu te aviso quando aparecer <b>{kw}</b>\n\npara cancelar, me envie /tirar {kw}\n\n🐆'
REMOVED_CUSTOM = "pronto, tirei <b>{kw}</b> ✨"
NONE_CUSTOM = "você não está inscrita nesse produto 🐆"

_PRICE_RE = re.compile(r"(?:r\$|\$|£|us\$)\s*(\d{1,3}(?:[.,]\d{3})*(?:[.,]\d{1,2})?|\d+(?:[.,]\d{1,2})?)", re.I)


def load_json(path, default):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default


def api(method, payload):
    req = urllib.request.Request(
        "https://api.telegram.org/bot%s/%s" % (BOT_TOKEN, method),
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "User-Agent": UA})
    ultima = None
    for tentativa in range(3):
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                return json.loads(resp.read().decode("utf-8", "replace"))
        except OSError as e:  # rede transitoria (reset, timeout); HTTPError passa
            if isinstance(e, urllib.error.HTTPError):
                raise
            ultima = e
            time.sleep(2 * (tentativa + 1))
    raise ultima


def manda(chat_id, texto, html=False):
    payload = {"chat_id": chat_id, "text": texto, "disable_web_page_preview": True}
    if html:
        payload["parse_mode"] = "HTML"
    try:
        api("sendMessage", payload)
        return True
    except Exception as e:
        print("sendMessage falhou:", e, file=sys.stderr)
        return False


def encaminha(chat_id, msg):
    """copyMessage preserva o post como ele e; fallback texto puro."""
    try:
        api("copyMessage", {"chat_id": chat_id,
                            "from_chat_id": msg["chat"]["id"],
                            "message_id": msg["message_id"]})
        return True
    except Exception:
        bruto = msg.get("text") or msg.get("caption") or ""
        if bruto:
            return manda(chat_id, bruto[:1000])
        return False


def _to_float(raw):
    raw = raw.strip()
    m = re.search(r"[.,](\d{1,2})$", raw)
    if m:
        whole = re.sub(r"[.,]", "", raw[:m.start()])
        return float("%s.%s" % (whole or "0", m.group(1)))
    return float(re.sub(r"[.,]", "", raw))


def _vals(texto):
    out = []
    for raw in _PRICE_RE.findall(texto or ""):
        try:
            v = _to_float(raw)
        except ValueError:
            continue
        if v > 0:
            out.append(v)
    return out


def _fatia_utf16(texto, ent):
    """Telegram conta offset/length em unidades UTF-16."""
    b = (texto or "").encode("utf-16-le")
    s = b[ent["offset"] * 2:(ent["offset"] + ent["length"]) * 2]
    return s.decode("utf-16-le", "ignore")


def eh_oferta(msg, cfg):
    """Criterio do /hot: preco do produto > min_price E desconto > min_pct
    sobre o valor tachado (sem tachado, o maior valor do texto)."""
    texto = msg.get("text") or msg.get("caption") or ""
    allv = _vals(texto)
    if not allv:
        return False
    struck = []
    for ent in msg.get("entities") or msg.get("caption_entities") or []:
        if ent.get("type") == "strikethrough":
            struck += _vals(_fatia_utf16(texto, ent))
    ref = max(struck) if struck else max(allv)
    rest = list(allv)
    for v in struck:
        if v in rest:
            rest.remove(v)
    price = min(rest) if rest else None
    if price is None or price <= float(cfg.get("deal_min_price", 10)):
        return False
    if ref <= price:
        return False
    return (ref - price) / ref * 100 > float(cfg.get("deal_min_discount_pct", 30))


def comando(uid, texto, user, cfg):
    """Processa DM. Retorna (resposta, html) ou (None, False)."""
    partes = texto.strip().split(None, 1)
    cmd = partes[0].lower().lstrip("/").split("@")[0] if partes[0].startswith("/") else ""
    arg = (partes[1] if len(partes) > 1 else "").strip().lower()

    if user.get("pending") == "custom" and not cmd:
        kw = texto.strip().lower()
        palavras = user.setdefault("palavras", [])
        if kw in palavras:
            user["pending"] = None
            return ("\"%s\" ja ta na tua lista 🐆" % kw, False)
        if len(palavras) >= MAX_PALAVRAS_POR_PESSOA:
            user["pending"] = None
            return ("limite de %d palavras; tira uma com /tirar <palavra>" % MAX_PALAVRAS_POR_PESSOA, False)
        palavras.append(kw)
        user["pending"] = None
        return (OK_CUSTOM.format(kw=kw), True)

    if cmd == "start":
        return ("oi! eu te aviso das promoções do jeito que tu escolher 🐆\n\n" + MENU, True)
    if cmd == "onsaronrona":
        return (MENU, True)
    if cmd in _RESUMO_MODO:
        user["modo"] = cmd
        return ("pronto, tuas notificações estão ativas: %s ✨\n\n%s" % (_RESUMO_MODO[cmd], _BODY), True)
    if cmd == "custom":
        user["pending"] = "custom"
        return (ASK_CUSTOM, False)
    if cmd == "tirar":
        palavras = user.setdefault("palavras", [])
        if arg and arg in palavras:
            palavras.remove(arg)
            return (REMOVED_CUSTOM.format(kw=arg), True)
        return (NONE_CUSTOM, False)
    return (None, False)


def main():
    cfg = load_json(CONFIG_PATH, {}).get("palavras_chave", {})
    if not cfg.get("ativado", False):
        print("notificacoes desativadas no config")
        return
    if not BOT_TOKEN:
        print("sem token (PALAVRAS_BOT_TOKEN)", file=sys.stderr)
        return

    state = load_json(STATE_PATH, {"offset": 0, "users": {}})
    offset = int(state.get("offset", 0))
    users = state.setdefault("users", {})
    hoje = datetime.now(TZ).date().isoformat()

    # long-poll em loop: cada run fica ~POLL_SECONDS ouvindo, resposta em
    # segundos; o workflow encadeia o proximo run quase sem buraco.
    deadline = time.time() + int(os.environ.get("POLL_SECONDS", "270"))
    total_updates = 0
    enviados = 0
    while True:
        updates = api("getUpdates", {"offset": offset, "timeout": 25, "limit": 100}).get("result", [])
        total_updates += len(updates)
        for up in updates:
            proximo = up["update_id"] + 1
            msg = up.get("message") or up.get("channel_post") or {}
            chat = msg.get("chat") or {}
            bruto = msg.get("text") or msg.get("caption") or ""
            if not bruto:
                offset = max(offset, proximo)
                continue

            if chat.get("type") == "private":
                user = users.setdefault(str(chat["id"]), {"modo": None, "palavras": []})
                resp, html = comando(chat["id"], bruto, user, cfg)
                if resp and not manda(chat["id"], resp, html):
                    # envio falhou de verdade: nao consome o update,
                    # a proxima rodada/run tenta de novo
                    break
                offset = max(offset, proximo)
                continue

            # post em grupo/canal: entrega por assinatura
            texto = bruto.lower()
            oferta = eh_oferta(msg, cfg)
            for uid, user in users.items():
                if uid == str(chat.get("id")):
                    continue
                if user.get("dia") != hoje:
                    user["dia"], user["enviados"] = hoje, 0
                hit_palavra = any(re.search(r"\b%s\b" % re.escape(p), texto)
                                  for p in user.get("palavras", []))
                modo = user.get("modo")
                entregar = False
                if hit_palavra:
                    entregar = True  # palavra-chave nao conta no limite
                elif modo == "all":
                    entregar = True
                elif modo == "hot" and oferta:
                    entregar = True
                elif modo == "regular" and oferta and user["enviados"] < int(cfg.get("regular_diario", 5)):
                    entregar = True
                elif modo == "single" and oferta and user["enviados"] < 1:
                    entregar = True
                if not entregar:
                    continue
                if encaminha(int(uid), msg):
                    enviados += 1
                    if not hit_palavra:
                        user["enviados"] += 1
                    time.sleep(1)
            offset = max(offset, proximo)

        # estado salvo a cada rodada do loop (sobrevive a runner morto)
        os.makedirs(os.path.dirname(STATE_PATH), exist_ok=True)
        with open(STATE_PATH, "w", encoding="utf-8") as f:
            json.dump({"offset": offset, "users": users}, f, ensure_ascii=False)

        if time.time() >= deadline:
            break

    print("updates: %d | inscritos: %d | entregues: %d" % (total_updates, len(users), enviados))


if __name__ == "__main__":
    main()
