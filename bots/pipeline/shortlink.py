"""Pipeline (NAO e especialista): gera link de afiliado Shopee (generateShortLink) para URLs de produto.
Entrada: env URLS (uma por linha). Saida: data/shortlinks.json {url: short}."""
import os, json, time, hashlib, urllib.request
app, sec = os.environ["SHOPEE_APP_ID"], os.environ["SHOPEE_SECRET"]
out = {}
for u in [x.strip() for x in os.environ.get("URLS", "").splitlines() if x.strip()]:
    q = 'mutation{generateShortLink(input:{originUrl:%s}){shortLink}}' % json.dumps(u)
    p = json.dumps({"query": q}, separators=(",", ":")); ts = str(int(time.time()))
    sig = hashlib.sha256((app + ts + p + sec).encode()).hexdigest()
    req = urllib.request.Request("https://open-api.affiliate.shopee.com.br/graphql", p.encode(),
        {"Content-Type": "application/json", "Authorization": "SHA256 Credential=%s, Timestamp=%s, Signature=%s" % (app, ts, sig)})
    for t in range(3):
        try:
            d = json.load(urllib.request.urlopen(req, timeout=25))
            out[u] = (d.get("data") or {}).get("generateShortLink", {}).get("shortLink") or ("ERRO " + str(d.get("errors"))[:120]); break
        except Exception as e:
            out[u] = "ERRO " + str(e)[:100]; time.sleep(3)
    time.sleep(1)
json.dump(out, open("data/shortlinks.json", "w"), indent=1)
print(json.dumps(out, indent=1))
