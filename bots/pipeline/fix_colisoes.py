"""Corrige colisoes de link_afiliado no lote5: mesmo shortlink Shopee em produtos diferentes.
Decisao da Maite (85045701): resolver via API da Shopee (generateShortLink), sem abrir PDPs.
Para cada linha de um grupo em colisao, gera um shortlink NOVO a partir do link_original
(que tem shop/item id do produto certo) e substitui. Saida: data/lote5.csv atualizado,
data/colisoes_map.json com o detalhe por linha, e data/vitrine_shopee.csv com links atualizados.
"""
import os, csv, json, time, hashlib, urllib.request, re, sys

app, sec = os.environ["SHOPEE_APP_ID"], os.environ["SHOPEE_SECRET"]
API = "https://open-api.affiliate.shopee.com.br/graphql"
PAT = re.compile(r"shopee\.com\.br/(?:product/)?(\d+)/(\d+)")


def gql(query):
    p = json.dumps({"query": query}, separators=(",", ":"))
    ts = str(int(time.time()))
    sig = hashlib.sha256((app + ts + p + sec).encode()).hexdigest()
    req = urllib.request.Request(API, p.encode(), {
        "Content-Type": "application/json",
        "Authorization": "SHA256 Credential=%s, Timestamp=%s, Signature=%s" % (app, ts, sig)})
    return json.load(urllib.request.urlopen(req, timeout=25))


def gen_short(origin):
    q = 'mutation{generateShortLink(input:{originUrl:%s}){shortLink}}' % json.dumps(origin)
    for t in range(3):
        try:
            d = gql(q)
            link = ((d.get("data") or {}).get("generateShortLink") or {}).get("shortLink")
            if link:
                return link
            err = str(d.get("errors"))[:150]
        except Exception as e:
            err = str(e)[:120]
        time.sleep(3)
    return "ERRO " + err


rows = list(csv.DictReader(open("data/lote5.csv", encoding="utf-8")))
fns = list(rows[0].keys())

# grupos de colisao: mesmo link_afiliado shopee em >1 produto distinto
by_link = {}
for i, r in enumerate(rows):
    l = (r.get("link_afiliado") or "").strip()
    if "s.shopee.com.br" in l:
        by_link.setdefault(l, {}).setdefault(r.get("produto", ""), []).append(i)

colisoes = {l: v for l, v in by_link.items() if len(v) > 1}
alvos = sorted({i for v in colisoes.values() for ii in v.values() for i in ii})
print("links em colisao:", len(colisoes), "| linhas afetadas:", len(alvos), flush=True)

# colisoes nao-shopee (so para relato)
nl = {}
for i, r in enumerate(rows):
    l = (r.get("link_afiliado") or "").strip()
    if l and "s.shopee.com.br" not in l:
        nl.setdefault(l, set()).add(r.get("produto", "")[:40])
nl = {k: v for k, v in nl.items() if len(v) > 1}
print("colisoes nao-shopee (fora do escopo):", len(nl), flush=True)

mapa = []
ok = erro = 0
for n, i in enumerate(alvos):
    r = rows[i]
    old = (r.get("link_afiliado") or "").strip()
    orig = (r.get("link_original") or "").strip()
    m = PAT.search(orig)
    if not m:
        erro += 1
        mapa.append({"produto": r.get("produto", ""), "old": old, "new": "", "status": "ERRO link_original sem shop/item id"})
        continue
    new = gen_short(orig)
    if new.startswith("ERRO"):
        erro += 1
        mapa.append({"produto": r.get("produto", ""), "old": old, "new": "", "status": new})
    else:
        ok += 1
        r["link_afiliado"] = new
        mapa.append({"produto": r.get("produto", ""), "old": old, "new": new,
                     "status": "ok", "shop": m.group(1), "item": m.group(2)})
    if n % 25 == 0:
        print("progresso", n, "ok", ok, "erro", erro, flush=True)
    time.sleep(1)

with open("data/lote5.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=fns)
    w.writeheader()
    w.writerows(rows)
json.dump(mapa, open("data/colisoes_map.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# reflete no vitrine_shopee.csv (mesma chave: produto + link antigo)
try:
    v = list(csv.DictReader(open("data/vitrine_shopee.csv", encoding="utf-8")))
    vf = list(v[0].keys())
    lut = {(m_["produto"], m_["old"]): m_["new"] for m_ in mapa if m_["status"] == "ok"}
    nv = 0
    for r in v:
        k = (r.get("produto", ""), (r.get("link_afiliado") or "").strip())
        if k in lut:
            r["link_afiliado"] = lut[k]
            nv += 1
    with open("data/vitrine_shopee.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=vf)
        w.writeheader()
        w.writerows(v)
    print("vitrine_shopee.csv atualizado:", nv, flush=True)
except FileNotFoundError:
    pass

print("FIM ok", ok, "erro", erro, flush=True)
