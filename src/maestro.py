"""Maestro: dispara workflows por horario, sem cron do GitHub nem agente.
Roda a cada ~10 min dentro da auto-cadeia do keepalive. Sem estado: consulta as runs pela API."""
import os, json, urllib.request
from datetime import datetime, timedelta, timezone
R = os.environ["GITHUB_REPOSITORY"]; T = os.environ["GH_TOKEN"]
BRT = timezone(timedelta(hours=-3))
now = datetime.now(BRT)
def api(path, data=None):
    req = urllib.request.Request("https://api.github.com/repos/%s/%s" % (R, path),
        data=json.dumps(data).encode() if data is not None else None,
        method="POST" if data is not None else "GET",
        headers={"Authorization": "Bearer " + T, "Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        b = r.read(); return json.loads(b) if b else {}
def runs(wf, n=10):
    try: return api("actions/workflows/%s/runs?per_page=%d" % (wf, n)).get("workflow_runs", [])
    except Exception as e: print("erro runs", wf, e); return []
def ts(x): return datetime.fromisoformat(x["created_at"].replace("Z", "+00:00"))
def dispatch(wf):
    try: api("actions/workflows/%s/dispatches" % wf, {"ref": "main"}); print("disparado", wf)
    except Exception as e: print("erro dispatch", wf, e)
def hoje(h, m=0): return now.replace(hour=h, minute=m, second=0, microsecond=0)

# 1) organizador: garante a cadeia viva
org = runs("organizador.yml", 3)
if not any(x["status"] in ("queued", "in_progress") for x in org) and (not org or datetime.now(timezone.utc) - ts(org[0]) > timedelta(minutes=8)):
    dispatch("organizador.yml")

# 2) avisos: sorteio diario a partir de 00h05 BRT
a = runs("avisos.yml", 3)
if now >= hoje(0, 5) and not any(ts(x) >= hoje(0, 5) for x in a):
    dispatch("avisos.yml")

# 3) reacoes: 12h, 18h, 23:59 BRT (janela de 3h)
for h, m in ((12, 0), (18, 0), (23, 59)):
    t = hoje(h, m)
    if t <= now < t + timedelta(hours=3):
        rr = runs("reacoes.yml", 5)
        if not any(ts(x) >= t for x in rr): dispatch("reacoes.yml")

# 4) especialistas: um por ciclo, janela slot-30..slot-5 min; nunca com outro rodando
SL = {"pets": [(6, 30)], "domesticos": [(7, 0)], "eletronicos": [(7, 30)], "esportes": [(8, 0)],
      "livros": [(9, 0)], "jardinagem": [(10, 0)], "hobbies": [(10, 30)], "camping": [(11, 0)],
      "carros": [(11, 0)], "calcados": [(11, 30)], "unhas": [(11, 30)], "esotericos": [(11, 30)],
      "acessorios": [(11, 30)], "moda": [(11, 30)]}
busy = False
for top in SL:
    if any(x["status"] in ("queued", "in_progress") for x in runs("especialista_%s.yml" % top, 2)): busy = True
if not busy:
    done = False
    for top, sl in SL.items():
        for h, m in sl:
            for add in (0, 6, 12):
                s = hoje(h, m) + timedelta(hours=add)
                if s.date() != now.date() or not (s - timedelta(minutes=30) <= now < s - timedelta(minutes=5)): continue
                if not any(ts(x) >= s - timedelta(minutes=35) for x in runs("especialista_%s.yml" % top, 5)):
                    dispatch("especialista_%s.yml" % top); done = True; break
            if done: break
        if done: break
