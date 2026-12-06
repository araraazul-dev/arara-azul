#!/usr/bin/env python3
"""ESPIAO: unica funcao = ler os canais publicos de promocao e entregar os
posts novos ao curadoria (data/espiao_fila.json). Nao valida, nao posta.
Bot: @nspntdspybot (secret TELEGRAM_BOT_TOKEN_VARREDURA), usado so para avisar
falha de leitura no adm quando for membro dele. A leitura e a pagina publica
t.me/s/<canal> (nenhum bot le canal alheio sem ser membro).
Fluxo: espiao -> curadoria (valida) -> organizador."""
import json, os, sys, time
from datetime import datetime, timezone
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import curadoria as C

ROOT = C.ROOT
SEEN = os.path.join(ROOT, "data", "espiao_seen.json")
FILA = os.path.join(ROOT, "data", "espiao_fila.json")


def main():
    cfg = C.load_json(C.CONFIG_PATH, {})
    seen = C.load_json(SEEN, {"bootstrap_done": False, "refs": {}})
    refs = seen.setdefault("refs", {})
    legado = C.load_json(C.STATE_PATH, {}).get("posts", {})
    fila = C.load_json(FILA, [])
    novos = 0
    for channel in cfg.get("channels", []):
        _, status, page = C.fetch("https://t.me/s/" + channel)
        if status != 200 or not page:
            print("canal %s: falha ao ler (HTTP %s)" % (channel, status), file=sys.stderr)
            continue
        for post in C.parse_channel_page(page, channel):
            if post["ref"] in refs or post["ref"] in legado:
                continue
            refs[post["ref"]] = datetime.now(timezone.utc).isoformat()
            if not seen.get("bootstrap_done") and not legado:
                continue
            if post["links"]:
                fila.append(post)
                novos += 1
    seen["bootstrap_done"] = True
    cutoff = time.time() - 60 * 24 * 3600
    for k in [k for k, v in refs.items() if (C._iso_to_ts(v) or 9e18) < cutoff]:
        del refs[k]
    with open(SEEN, "w", encoding="utf-8") as f:
        json.dump(seen, f, ensure_ascii=False, indent=1)
    with open(FILA, "w", encoding="utf-8") as f:
        json.dump(fila[-500:], f, ensure_ascii=False, indent=1)
    print("espiao: %d posts novos entregues ao curadoria (fila %d)" % (novos, len(fila)))


if __name__ == "__main__":
    main()
