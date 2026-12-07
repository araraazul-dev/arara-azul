#!/usr/bin/env python3
"""ORGANIZADOR (novo). Bot: @nspntdorganizerbot (TELEGRAM_BOT_TOKEN_ORGANIZADOR).
Roda a cada 5 min no GitHub, sem Instinct. Faz so isto:
 1. descobre pelo cronograma (data/cronograma_postagem.json) o slot que comeca
    em ate 15 min (T-15) e quais topicos ele tem;
 2. junta so os itens desses topicos (dedupe por oferta, fica o MAIS BARATO),
    grava data/digest.json (so o slot) e abre a entrega em data/entregas.json;
 3. posta "instinct acionada" no grupo (unica mensagem dele alem de alertas);
 4. alerta no adm se o digest nao foi gravado ate T-10 ou se a entrega nao foi
    confirmada (postou_em) em 20 min. Nada de listas, status ou logs postados.
O Instinct acorda por horario (wake T-15), le data/digest.json e grava
comecou_em/postou_em em data/entregas.json."""
import json, os, re, sys, urllib.request, urllib.parse
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo
sys.path.insert(0, str(Path(__file__).resolve().parent))
import organizador as O

ROOT = O.ROOT
CRON = ROOT / "data" / "cronograma_postagem.json"
DIGEST = ROOT / "data" / "digest.json"
ENTREGAS = ROOT / "data" / "entregas.json"
ESTADO = ROOT / "data" / "organizador_novo_estado.json"
ADM = "-5387656596"
GRUPO = os.environ.get("ORGANIZADOR_GRUPO_ID", "-1005612336690")
TOKEN = (os.environ.get("TELEGRAM_BOT_TOKEN_ORGANIZADOR") or "").strip()
ESPERA_CONFIRMA_MIN = 45


def tg(chat, texto):
    if not TOKEN:
        print("sem token:", texto); return False
    d = urllib.parse.urlencode({"chat_id": chat, "text": texto, "disable_notification": "true"}).encode()
    try:
        r = json.load(urllib.request.urlopen("https://api.telegram.org/bot%s/sendMessage" % TOKEN, d, timeout=20))
        return bool(r.get("ok"))
    except Exception as e:
        print("telegram falhou:", e, file=sys.stderr); return False


def alerta(msg, est, chave):
    if chave in est["alertas"]:
        return
    est["alertas"].append(chave)
    h = datetime.now(ZoneInfo("America/Sao_Paulo")).strftime("%H:%M")
    tg(ADM, "\u26a0\ufe0f Organizador: %s (%s BRT)" % (msg, h))


def chave_oferta(it):
    base = it.get("link_original") or O.norm(it.get("titulo") or "")
    base = re.sub(r"[?#].*$", "", str(base))
    m = re.search(r"/dp/([A-Z0-9]{10})|/gp/product/([A-Z0-9]{10})", base)
    if m:
        return "A:" + (m.group(1) or m.group(2))
    m = re.search(r"MLB-?(\d{6,})", base)
    if m:
        return "MLB:" + m.group(1)
    m = re.search(r"i\.(\d+\.\d+)", base)
    if m:
        return "SP:" + m.group(1)
    return base


NAOPOST = ROOT / "data" / "naopost_log.jsonl"


def naopost(slot, it, motivo):
    """Grava o motivo de cada aprovado que NAO foi postado (regra dela, 07/12)."""
    try:
        with open(NAOPOST, "a", encoding="utf-8") as f:
            f.write(json.dumps({"ts": datetime.now(timezone.utc).isoformat(), "slot": slot,
                                "topico": it.get("topico"), "mkt": it.get("marketplace"),
                                "titulo": (it.get("titulo") or "")[:100], "chave": chave_oferta(it),
                                "motivo": motivo}, ensure_ascii=False) + "\n")
    except Exception as e:
        print("naopost falhou:", e)


def main():
    cfg = O.load(CRON, {})
    tz = ZoneInfo(cfg.get("timezone", "America/Sao_Paulo"))
    ant = int(cfg.get("antecedencia_min", 15))
    agora = datetime.now(tz)
    hoje = agora.date().isoformat()
    est = O.load(ESTADO, {})
    if est.get("data") != hoje:
        est = {"data": hoje, "feitos": {}, "alertas": [], "vistos": [], "cursor": est.get("cursor", {})}
    est.setdefault("alertas", []); est.setdefault("cursor", {})
    entregas = O.load(ENTREGAS, [])
    topicos_validos = set(O.load(ROOT / "config.json", {}).get("topics", {}).keys())

    for s in cfg.get("slots", []):
        H, M = map(int, s["horario"].split(":"))
        t_slot = agora.replace(hour=H, minute=M, second=0, microsecond=0)
        t_ini = t_slot - timedelta(minutes=ant)
        chave = s["horario"]
        # alerta: digest nao gravado ate T-10
        if agora >= t_slot - timedelta(minutes=10) and agora < t_slot and chave not in est["feitos"]:
            pass  # a entrega abaixo ainda roda; se falhar o alerta sai no proximo ciclo
        if not (t_ini <= agora < t_slot + timedelta(minutes=30)) or chave in est["feitos"]:
            continue
        itens = [i for i in O.coletar(topicos_validos) if i["topico"] in s["topicos"]]
        itens = [i for i in itens if O.T(i.get("ts") or "", tz) > O.T(est["cursor"].get(i["topico"], hoje + "T00:00:00-03:00"), tz)]
        melhor = {}
        for it in itens:
            k = chave_oferta(it)
            p = it.get("preco")
            if k in melhor:
                naopost(chave, it if (p is None or melhor[k].get("preco") is None or p >= melhor[k]["preco"]) else melhor[k], "duplicado no slot")
            if k not in melhor or (p is not None and (melhor[k].get("preco") is None or p < melhor[k]["preco"])):
                melhor[k] = it
        est.setdefault("vistos", [])
        for k, v in melhor.items():
            if k in est["vistos"]:
                naopost(chave, v, "duplicado: ja entregue em slot anterior")
            elif (v.get("marketplace") or "") == "ml" or "meli.la" in str(v.get("link_original") or ""):
                naopost(chave, v, "ml: sem meli.la dela e sem acesso ao ML")
        melhor = {k: v for k, v in melhor.items() if k not in est["vistos"]}
        est["vistos"].extend(melhor.keys())
        posts = sorted(melhor.values(), key=lambda x: (s["topicos"].index(x["topico"]), x.get("ts") or ""))
        if not posts and agora < t_slot:
            # sem itens ainda: nao fecha o slot antes da hora, tenta de novo no proximo ciclo
            print("slot %s sem itens por enquanto (tenta de novo ate %s)" % (chave, s["horario"])); continue
        est["feitos"][chave] = True
        for tp in s["topicos"]:
            est["cursor"][tp] = agora.isoformat()
        if not posts:
            entregas.append({"slot": chave, "topicos": s["topicos"], "rodada": s.get("rodada"), "acionou_em": agora.isoformat(),
                             "comecou_em": None, "postou_em": agora.isoformat(), "itens": 0, "obs": "sem itens novos"})
            alerta("slot %s (%s) sem itens novos no digest: nada a postar" % (chave, ",".join(s["topicos"])), est, "vazio-%s-%s" % (hoje, chave))
            print("slot %s sem itens" % chave); continue
        ent = {"slot": chave, "topicos": s["topicos"], "rodada": s.get("rodada"),
               "acionou_em": agora.isoformat(), "comecou_em": None, "postou_em": None, "itens": len(posts)}
        O.save(DIGEST, {"gerado_em": agora.isoformat(), "slot": chave, "topicos": s["topicos"], "posts": posts})
        entregas.append(ent)
        # o aviso "instinct acionada" no grupo foi removido: o bot nao e membro/admin la e o Instinct e acionado pelo gatilho dele
        print("slot %s: %d itens no digest" % (chave, len(posts)))

    # alerta: entrega sem confirmacao
    for e in entregas[-20:]:
        if e.get("postou_em") or e.get("comecou_em") or e.get("postados_msg_ids") or not e.get("acionou_em"):
            continue
        if O.T(e["acionou_em"], tz) + timedelta(minutes=ESPERA_CONFIRMA_MIN) < agora and O.T(e["acionou_em"], tz).date().isoformat() == hoje:
            alerta("slot %s sem confirmacao do Instinct em %d min" % (e["slot"], ESPERA_CONFIRMA_MIN), est, "conf-%s-%s" % (hoje, e["slot"]))
    O.save(ENTREGAS, entregas[-200:])
    O.save(ESTADO, est)


if __name__ == "__main__":
    main()
