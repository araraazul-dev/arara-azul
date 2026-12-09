"""Vitrine: coleta imagem/preco dos produtos Shopee comprados do lote5 via affiliate API (productOfferV2).
Entrada: data/lote5.csv (loja,origem,produto,link_original,link_afiliado,...)
Saida: data/vitrine_shopee.csv (produto,link_afiliado,imagem,preco,preco_original)
preco_original e derivado de price/(1-priceDiscountRate/100) quando priceDiscountRate>0; vazio se nao houver desconto.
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


rows = list(csv.DictReader(open("data/lote5.csv", encoding="utf-8")))
comp = [r for r in rows if r.get("loja") == "Shopee" and r.get("origem") == "comprado"]
print("shopee comprados:", len(comp), flush=True)

out = open("data/vitrine_shopee.csv", "w", encoding="utf-8", newline="")
w = csv.writer(out)
w.writerow(["produto", "link_afiliado", "imagem", "preco", "preco_original"])
ok = fail = 0
for i, r in enumerate(comp):
    m = PAT.search(r.get("link_original", ""))
    if not m:
        fail += 1
        w.writerow([r.get("produto", ""), r.get("link_afiliado", ""), "", "", "ERRO url sem shop/item id"])
        continue
    shop, item = m.group(1), m.group(2)
    node = None
    for q in ('query{productOfferV2(itemId:%s,shopId:%s){nodes{productName productLink offerLink imageUrl price priceDiscountRate}}}' % (item, shop),
              'query{productOfferV2(itemId:%s){nodes{productName productLink offerLink imageUrl price priceDiscountRate}}}' % item):
        for t in range(3):
            try:
                d = gql(q)
                nodes = (((d.get("data") or {}).get("productOfferV2") or {}).get("nodes")) or []
                if nodes:
                    node = nodes[0]; break
                if not d.get("errors"):
                    break
            except Exception as e:
                print("retry", i, str(e)[:80], flush=True)
                time.sleep(3)
        if node:
            break
        time.sleep(0.5)
    if node:
        ok += 1
        try:
            price = float(node.get("price") or 0)
        except ValueError:
            price = 0
        dr = node.get("priceDiscountRate") or 0
        orig = round(price / (1 - dr / 100), 2) if (dr and price) else ""
        w.writerow([node.get("productName") or r.get("produto", ""), r.get("link_afiliado", ""),
                    node.get("imageUrl", ""), ("%.2f" % price) if price else "", orig])
    else:
        fail += 1
        w.writerow([r.get("produto", ""), r.get("link_afiliado", ""), "", "", "ERRO api"])
    out.flush()
    if i % 50 == 0:
        print(i, "ok", ok, "fail", fail, flush=True)
    time.sleep(0.7)
out.close()
print("FIM ok", ok, "fail", fail, flush=True)
sys.exit(0)
