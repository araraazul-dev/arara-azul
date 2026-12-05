#!/usr/bin/env python3
"""BOT 6 - ORGANIZADOR: fecha a lista do proximo turno para o posts agent.

Nos horarios fixos (padrao 06:55, 11:55 e 17:55, horario de Sao Paulo)
junta as saidas dos outros bots:

  - data/posted.json    (radar telegram - bots 1/5)
  - data/tabela.json    (bot 3 - zaffari/pao de acucar)  quando existir
  - data/pesquisa.json  (bot 4 - precos em marketplaces) quando existir

e grava data/digest.json: os posts do proximo turno, com os mesmos campos
do posted.json + topico e slot_horario, agrupados por turno. E o unico
ponto de contato da suite com o posts agent (Instinct), que le o arquivo
pelo GitHub e programa as postagens com imagem e titulo. Todos os outros
bots rodam sozinhos.

Sem flood: cada post do radar entra uma unica vez (controle por
ultima_geracao em data/organizador_estado.json).
"""

import json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "config.json"
POSTED = ROOT / "data" / "posted.json"
TABELA = ROOT / "data" / "tabela.json"
PESQUISA = ROOT / "data" / "pesquisa.json"
DIGEST = ROOT / "data" / "digest.json"
ESTADO = ROOT / "data" / "organizador_estado.json"


def load(path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return default


def hhmm_para_min(s):
    h, m = s.split(":")
    return int(h) * 60 + int(m)


def main():
    cfg = load(CONFIG, {}).get("organizador", {})
    if not cfg.get("ativado", True):
        print("organizador desativado no config.json")
        return

    tz = ZoneInfo(cfg.get("timezone", "America/Sao_Paulo"))
    agora = datetime.now(tz)
    hoje = agora.date().isoformat()
    agora_min = agora.hour * 60 + agora.minute
    horarios = cfg.get("horarios", ["06:55", "11:55", "17:55"])
    turnos = cfg.get("turnos", {"manha": "07:00", "tarde": "12:00", "noite": "18:00"})
    nomes = list(turnos.keys())

    estado = load(ESTADO, {})
    feitos = estado.get("feitos", {}) if estado.get("data") == hoje else {}

    # primeira rodada do dia cujo horario ja passou e ainda nao rodou
    idx = None
    for i, h in enumerate(horarios):
        if agora_min >= hhmm_para_min(h) and not feitos.get(h):
            idx = i
            break
    if idx is None:
        return

    nome_turno = nomes[min(idx, len(nomes) - 1)]
    slot = turnos[nome_turno]
    desde = estado.get("ultima_geracao") or (hoje + "T00:00:00")

    posts = []

    # radar telegram (bots 1/5): tudo que entrou desde a ultima geracao
    for p in load(POSTED, []):
        if p.get("veredito") == "reprovado":
            continue
        if p.get("ts", "") <= desde:
            continue
        posts.append({
            "ts": p.get("ts"),
            "message_id": p.get("message_id"),
            "titulo": p.get("titulo"),
            "texto_original": p.get("texto_original"),
            "preco": p.get("preco"),
            "preco_de": p.get("preco_de"),
            "link_original": p.get("link_original"),
            "marketplace": p.get("marketplace"),
            "veredito": p.get("veredito"),
            "topico": p.get("topico_sugerido"),
            "slot_horario": slot,
            "fonte": p.get("fonte"),
        })

    # bots 3 e 4: listas de postaveis geradas hoje depois da ultima geracao
    for caminho, origem in ((TABELA, "tabela"), (PESQUISA, "pesquisa")):
        dados = load(caminho, {})
        if not isinstance(dados, dict):
            continue
        if dados.get("gerado_em", "") <= desde or not dados.get("gerado_em", "").startswith(hoje):
            continue
        for p in dados.get("postaveis", []):
            item = dict(p)
            item.setdefault("topico", "general")
            item["slot_horario"] = slot
            item["fonte"] = item.get("fonte") or origem
            posts.append(item)

    posts.sort(key=lambda x: (x.get("topico") or "", x.get("ts") or ""))

    digest = {
        "gerado_em": agora.isoformat(),
        "turno": nome_turno,
        "slot_horario": slot,
        "posts": posts,
    }
    DIGEST.write_text(json.dumps(digest, ensure_ascii=False, indent=1) + "\n",
                      encoding="utf-8")

    feitos[horarios[idx]] = True
    estado = {"data": hoje, "feitos": feitos,
              "ultima_geracao": agora.isoformat()}
    ESTADO.write_text(json.dumps(estado, ensure_ascii=False, indent=1) + "\n",
                      encoding="utf-8")
    print("digest do turno %s (slot %s): %d posts" % (nome_turno, slot, len(posts)))


if __name__ == "__main__":
    main()
