#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Revisor (bot do Telegram, roda sozinho no GitHub Actions; nao depende de agente).
Le cada post novo do grupo de promocoes (encaminha pro adm e apaga o encaminhado), confere
TITULO (padrao 67314228 + regra de titulo: produto+marca, peso so racao, potencia so eletro)
e FOTO (halo/base branca, tamanho, centro, resolucao). Titulo com peso/watts indevido e
corrigido na hora (editMessageCaption). Foto ruim ou titulo que nao da pra corrigir
sozinho: aviso no adm (uma vez por post) com o link do post e o motivo."""
import json, os, sys, time, re, tempfile, urllib.request, urllib.parse
sys.path.insert(0, os.path.dirname(__file__))
import revisor_foto_titulo as R
TOKEN = os.environ.get("REVISOR_BOT_TOKEN") or os.environ.get("TELEGRAM_BOT_TOKEN")
CHAT = int(os.environ.get("GRUPO_ID", "-1005612336690")); ADM = int(os.environ.get("ADM_ID", "-5387656596"))
ESTADO = os.path.join(os.path.dirname(__file__), "..", "data", "revisor_estado.json")
os.environ.setdefault("ONCA_BG", os.path.join(os.path.dirname(__file__), "..", "onsinha", "assets", "onca_bg.png"))
def api(m, **d):
    try:
        return json.load(urllib.request.urlopen(urllib.request.Request("https://api.telegram.org/bot%s/%s" % (TOKEN, m), urllib.parse.urlencode(d).encode()), timeout=30))
    except urllib.error.HTTPError as ex:
        try: return json.load(ex)
        except Exception: return {"ok": False, "description": str(ex)}
    except Exception as ex:
        return {"ok": False, "description": str(ex)}
def ler(mid):
    r = api("forwardMessage", chat_id=ADM, from_chat_id=CHAT, message_id=mid, disable_notification="true")
    if not r.get("ok"): return None, r.get("description", "")
    m = r["result"]; api("deleteMessage", chat_id=ADM, message_id=m["message_id"]); return m, ""
def html_de(m):
    t = m.get("caption") or ""; ents = m.get("caption_entities") or []
    u = t.encode("utf-16-le"); marks = []
    for en in ents:
        a = en["offset"] * 2; b = a + en["length"] * 2
        tag = {"text_link": 'a href="%s"' % en.get("url", ""), "bold": "b", "strikethrough": "s"}.get(en["type"])
        if tag: marks.append((a, b, tag))
    out = ""; i = 0; pts = sorted(set([0, len(u)] + [x for a, b, _ in marks for x in (a, b)]))
    for a, b in zip(pts, pts[1:]):
        seg = u[a:b].decode("utf-16-le", "ignore").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        ab = [x for x in marks if x[0] <= a and x[1] >= b]
        # abre na ordem b, s, a (mesma ordem do padrao: <b><s>..</s></b>, <a><..>)
        ordem = sorted(ab, key=lambda x: {"b": 0, "s": 1}.get(x[2], 2))
        out += "".join("<%s>" % x[2] for x in ordem) + seg + "".join("</%s>" % x[2].split()[0] for x in reversed(ordem))
    return out
def main():
    est = json.load(open(ESTADO)) if os.path.exists(ESTADO) else {"ultimo_id": int(os.environ.get("INICIO", "384")), "avisados": {}, "corrigidos": {}}
    ult = est["ultimo_id"]; novos = []; falhas = 0; mid = ult
    t0 = time.time()
    while falhas < 6 and time.time() - t0 < 420:
        mid += 1
        m, desc = ler(mid)
        if m is None:
            if "retry" in desc.lower(): time.sleep(5); mid -= 1; continue
            falhas += 1; continue
        falhas = 0; est["ultimo_id"] = mid
        json.dump(est, open(ESTADO, "w"), ensure_ascii=False, indent=1)
        cap = m.get("caption") or ""
        if not m.get("photo") or "☆" not in cap: continue
        h = html_de(m); erros = []
        tit = R.titulo(h)
        reg = R.regra_titulo(re.search(r"☆ ([^<]+)<", h).group(1)) if re.search(r"☆ ([^<]+)<", h) else []
        erros += [x for x in tit if x not in reg]
        if reg:
            t = re.search(r"☆ ([^<]+)<", h).group(1); nt = R.corrige_titulo(t)
            if nt != t and not R.regra_titulo(nt):
                r = api("editMessageCaption", chat_id=CHAT, message_id=mid, caption=h.replace("☆ " + t, "☆ " + nt, 1), parse_mode="HTML")
                if r.get("ok"): est["corrigidos"][str(mid)] = [t, nt]; h = h.replace("☆ " + t, "☆ " + nt, 1)
                else: erros += reg
            else: erros += reg
        try:
            fid = m["photo"][-1]["file_id"]; fp = api("getFile", file_id=fid)["result"]["file_path"]
            tmp = tempfile.mktemp(suffix=".jpg")
            urllib.request.urlretrieve("https://api.telegram.org/file/bot%s/%s" % (TOKEN, fp), tmp)
            fe = R.foto(tmp)
            # so os defeitos confiaveis geram aviso; "vao interno"/"regiao branca" erram em produto de corpo branco
            erros += [x for x in fe if not x.startswith(("vao interno", "regiao branca")) and not (x.startswith("halo") and int(re.search(r"\((\d+)%", x).group(1)) < 75)]
        except Exception as ex:
            erros.append("nao consegui abrir a foto: %s" % ex)
        if erros and os.environ.get("DRY"): print(mid, erros)
        elif erros and str(mid) not in est["avisados"]:
            est["avisados"][str(mid)] = erros
            api("sendMessage", chat_id=ADM, disable_notification="true", disable_web_page_preview="true",
                text="🔎 Revisor: post https://t.me/c/%s/%d precisa de ajuste\n- %s" % (str(CHAT)[4:], mid, "\n- ".join(erros)))
    est["rodou_em"] = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    json.dump(est, open(ESTADO, "w"), ensure_ascii=False, indent=1)
    print("revisado ate", est["ultimo_id"], "corrigidos", len(est["corrigidos"]), "avisos", len(est["avisados"]))
if __name__ == "__main__": main()
