#!/usr/bin/env python3
"""BOT 6 - ORGANIZADOR.

Junta as promocoes aprovadas e decide o destino de cada uma:

  - (erro de preco/urgentes agora e funcao do curadoria, data/urgentes.json);
  - o resto entra na fila do topico e sai no horario do topico no
    cronograma de 3 turnos (cronograma.md, horario de Sao Paulo).

Fontes:
  data/posted.json    (radar telegram - bots 1/5)
  data/pesquisa.json  (bot 4 - precos em marketplaces) quando existir

Entrega: 15 minutos antes de cada horario do cronograma grava em
data/digest.json a lista dos topicos daquele horario, com tudo que chegou
desde a entrega anterior de cada topico. Cada entrega tambem fica em
data/digest_historico.json. A Instinct le o digest, prepara fotos e
titulos e faz a postagem, sempre no grupo mutado.
"""

import json
import re
import unicodedata
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "config.json"
POSTED = ROOT / "data" / "posted.json"
PESQUISA = ROOT / "data" / "pesquisa.json"
DIGEST = ROOT / "data" / "digest.json"
HISTORICO = ROOT / "data" / "digest_historico.json"
URGENTES = ROOT / "data" / "urgentes.json"
ESTADO = ROOT / "data" / "organizador_estado.json"

PALAVRAS_URGENTES = ["ultimas unidades", "ultimas pecas", "ultimos itens",
                     "poucas unidades", "restam", "ultima unidade",
                     "estoque limitado", "erro de preco"]


def load(path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return default


def save(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n",
                    encoding="utf-8")


def T(s, tz):
    """Instante de um texto ISO (sem fuso = horario de Sao Paulo)."""
    try:
        d = datetime.fromisoformat(s)
    except Exception:
        return datetime.min.replace(tzinfo=tz)
    return d if d.tzinfo else d.replace(tzinfo=tz)


def norm(s):
    s = unicodedata.normalize("NFKD", s or "")
    return "".join(c for c in s if not unicodedata.combining(c)).lower().strip()


def ler_cronograma(caminho, topicos):
    """Devolve [(minuto_do_dia, [topicos na ordem])] a partir do cronograma.md."""
    slots = []
    for linha in caminho.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^(\d{1,2})h(\d{2})?\s+(.+)$", linha.strip())
        if not m:
            continue
        minuto = int(m.group(1)) * 60 + int(m.group(2) or 0)
        nomes = [norm(x) for x in m.group(3).split(">")]
        nomes = [n for n in nomes if n in topicos]
        if nomes:
            slots.append((minuto, nomes))
    slots.sort(key=lambda x: x[0])
    return slots


def turno_de(minuto):
    return "manha" if minuto < 720 else ("tarde" if minuto < 1080 else "noite")


def eh_urgente(item, desconto_min, palavras):
    texto = norm(" ".join(str(item.get(k) or "") for k in ("titulo", "texto_original")))
    for p in palavras:
        if p in texto:
            return "ultimas unidades"
    try:
        preco, de = float(item["preco"]), float(item["preco_de"])
        if de > 0 and (de - preco) / de * 100 >= desconto_min:
            return "diferenca absurda de preco"
    except Exception:
        pass
    return None


# O topico vem do TIPO DO PRODUTO, nao da fonte (Maite: eletronicos e domesticos estavam caindo em carros).
_CARRO = ("automotiv", "para-brisa", "parabrisa", "pneu", "oleo de motor", "oleo motor", "aditivo", "capa de banco",
          "tapete automotivo", "cera automotiva", "bateria automotiva", "pastilha de freio", "palheta", "estepe",
          "multimidia", "som automotivo", "polidora", "cheirinho", "aromatizante veicular", "limpa vidro automotivo")
_ELETRO = ("camera veicular", "dashcam", "dash cam", "fone", "caixa de som", "smart tv", " tv ", "monitor", "celular",
           "smartphone", "smartwatch", "relogio inteligente", "carregador", "power bank", "tablet", "notebook",
           "roteador", "tv box", "streaming", "alexa", "echo dot", "mouse", "teclado", "webcam", "gopro", "drone")
_DOMEST = ("lavadora", "aspirador", "air fryer", "airfryer", "fritadeira", "ventilador", "ferro de passar", "ferro a vapor",
           "cafeteira", "moedor", "liquidificador", "batedeira", "panela eletrica", "panela de arroz", "omeleteira", "purificador", "microondas", "forno eletrico",
           "geladeira", "fogao", "secador de cabelo", "chapinha", "umidificador", "sanduicheira", "processador")


_BAZAR = ("pote ", "potes", "panela", "frigideira", "tabua de corte", "garrafa termica")

# prioridade dela (9/dez): cristais, palo santo, salvia branca e caixas de incenso = Esotericos
_ESO = ("palo santo", "salvia branca", "incenso", "defuma", "selenita", "pedra natural", "pedras naturais",
        "kit de cristais", "kit cristais", "cristal de quartzo", "quartzo rosa", "ametista", "pirita", "tarot", "oraculo")


def reclassificar_topico(titulo, texto, topico):
    t = " " + norm(" ".join(str(x or "") for x in (titulo, texto))) + " "
    # lista dela (data/taxonomia.json): potes, panelas, frigideiras, tabuas = Bazar (panela eletrica = Domesticos)
    if any(k in t for k in _ESO):
        return "esotericos"
    if topico in ("domesticos", "mercado", "general", "bazar") and any(k in t for k in _BAZAR) \
            and not any(k in t for k in ("panela eletrica", "panela de arroz", "ração", "racao")):
        return "bazar"
    if topico == "mercado" and any(k in t for k in _DOMEST) and "capsula" not in t:
        return "domesticos"  # lista dela: cafeteiras e moedores = Domesticos
    if topico not in ("carros", "general", "bazar", "camping", "viagens", "esportes"):
        return topico
    if any(k in t for k in _CARRO) and "camera veicular" not in t and "dashcam" not in t and "lavadora" not in t:
        return "carros"
    if any(k in t for k in _ELETRO):
        return "eletronicos"
    if any(k in t for k in _DOMEST):
        return "domesticos"
    return topico


def coletar(topicos):
    """Todos os itens aprovados novos, ja com topico normalizado."""
    itens = []
    for p in load(POSTED, []):
        if p.get("veredito") == "reprovado":
            continue
        itens.append({
            "ts": p.get("ts"),
            "message_id": p.get("message_id"),
            "titulo": p.get("titulo"),
            "texto_original": p.get("texto_original"),
            "preco": p.get("preco"),
            "preco_de": p.get("preco_de"),
            "link_original": p.get("link_original"),
            "marketplace": p.get("marketplace"),
            "veredito": p.get("veredito"),
            "topico": ("farmacia" if (lambda t: "lola from rio" in t or "lola cosmetics" in t or "eudora" in t or ("kit" in t and any(k in t for k in ("shampoo","condicionador","máscara capilar","mascara capilar"))))(((p.get("texto_original") or "") + " " + (p.get("titulo") or "")).lower()) else (norm(p.get("topico_sugerido")) or "general")),
            "fonte": p.get("fonte"),
        })
    for caminho, origem in ((PESQUISA, "pesquisa"),):
        dados = load(caminho, {})
        if not isinstance(dados, dict):
            continue
        for p in dados.get("postaveis", []):
            item = dict(p)
            item["ts"] = item.get("ts") or dados.get("gerado_em")
            item["topico"] = norm(item.get("topico")) or "general"
            item["fonte"] = item.get("fonte") or origem
            itens.append(item)
    for it in itens:
        it["topico"] = reclassificar_topico(it.get("titulo"), it.get("texto_original"), it["topico"])
        if it["topico"] not in topicos:
            it["topico"] = "general"
    return itens


def main():
    cfg = load(CONFIG, {}).get("organizador", {})
    if not cfg.get("ativado", True):
        print("organizador desativado no config.json")
        return

    topicos = set(load(CONFIG, {}).get("topics", {}).keys())
    tz = ZoneInfo(cfg.get("timezone", "America/Sao_Paulo"))
    agora = datetime.now(tz)
    hoje = agora.date().isoformat()
    agora_min = agora.hour * 60 + agora.minute
    antecedencia = int(cfg.get("antecedencia_min", 15))
    desconto_min = float(cfg.get("urgente_desconto_pct", 60))
    palavras = [norm(p) for p in cfg.get("urgente_palavras", PALAVRAS_URGENTES)]
    slots = ler_cronograma(ROOT / cfg.get("cronograma", "cronograma.md"), topicos)

    estado = load(ESTADO, {})
    feitos = estado.get("feitos", {}) if estado.get("data") == hoje else {}
    cursor = estado.get("cursor") or {}
    padrao = estado.get("ultima_geracao") or (hoje + "T00:00:00-03:00")
    urgentes_vistos = set(estado.get("urgentes_vistos", []))

    itens = coletar(topicos)

    # 1) erro de preco / ultimas unidades: sai da fila e vai para urgentes
    urgentes = load(URGENTES, {"itens": []})
    novos_urgentes = 0
    fila = []
    for it in itens:
        ts = T(it.get("ts") or "", tz)
        chave = "%s|%s" % (it.get("ts"), it.get("link_original") or it.get("titulo"))
        motivo = None  # urgentes agora sao do curadoria (68370893)
        if motivo:
            if chave not in urgentes_vistos and ts > T(padrao, tz):
                it["urgente_motivo"] = motivo
                it["gerado_em"] = agora.isoformat()
                urgentes["itens"].append(it)
                urgentes_vistos.add(chave)
                novos_urgentes += 1
            continue
        if ts > T(cursor.get(it["topico"], padrao), tz):
            fila.append(it)
    if novos_urgentes:
        urgentes["itens"] = urgentes["itens"][-100:]
        save(URGENTES, urgentes)

    # 2) fila: entrega 15 min antes de cada horario do cronograma
    entregas = []
    for minuto, nomes in slots:
        chave_slot = "%02d:%02d" % divmod(minuto, 60)
        if feitos.get(chave_slot) or agora_min < minuto - antecedencia:
            continue
        posts = []
        for nome in nomes + ["general"]:
            desde = T(cursor.get(nome, padrao), tz)
            for it in fila:
                if it["topico"] == nome and T(it.get("ts") or "", tz) > desde:
                    posts.append(dict(it, slot_horario=chave_slot))
            cursor[nome] = agora.isoformat()
        cursor["general"] = agora.isoformat()
        feitos[chave_slot] = True
        if posts:
            entregas.append({
                "gerado_em": agora.isoformat(),
                "turno": turno_de(minuto),
                "slot_horario": chave_slot,
                "topicos": nomes,
                "posts": sorted(posts, key=lambda x: (
                    nomes.index(x["topico"]) if x["topico"] in nomes else 99,
                    x.get("ts") or "")),
            })

    if entregas:
        save(DIGEST, {"gerado_em": agora.isoformat(), "entregas": entregas})
        hist = load(HISTORICO, [])
        hist.extend(entregas)
        save(HISTORICO, hist[-60:])
        for e in entregas:
            print("entrega %s (%s): %d posts" % (e["slot_horario"], ",".join(e["topicos"]), len(e["posts"])))

    save(ESTADO, {"data": hoje, "feitos": feitos, "cursor": cursor,
                  "ultima_geracao": estado.get("ultima_geracao") or padrao,
                  "urgentes_vistos": sorted(urgentes_vistos)[-500:]})
    if novos_urgentes:
        print("urgentes novos: %d" % novos_urgentes)


if __name__ == "__main__":
    main()
