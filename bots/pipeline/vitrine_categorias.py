"""Categorias Shopee (pedido 85108079): para cada link da vitrine (data/vitrine_cat_input.csv),
puxa productCatIds via productOfferV2 e resolve nomes nivel1/nivel2.
Descobre queries de categoria via introspeccao do schema GraphQL da API de afiliados.
Saida: data/vitrine_categorias.csv (link_afiliado,categoria_nivel1,categoria_nivel2,cat_ids)
e data/vitrine_cat_tree.json (id -> nome, com parent).
"""
import os, csv, json, time, hashlib, urllib.request

app, sec = os.environ["SHOPEE_APP_ID"], os.environ["SHOPEE_SECRET"]
API = "https://open-api.affiliate.shopee.com.br/graphql"


def gql(query):
    p = json.dumps({"query": query}, separators=(",", ":"))
    ts = str(int(time.time()))
    sig = hashlib.sha256((app + ts + p + sec).encode()).hexdigest()
    req = urllib.request.Request(API, p.encode(), {
        "Content-Type": "application/json",
        "Authorization": "SHA256 Credential=%s, Timestamp=%s, Signature=%s" % (app, ts, sig)})
    return json.load(urllib.request.urlopen(req, timeout=25))



if os.environ.get("PROBE") == "1":
    def unwrap(t):
        while t and t.get("kind") in ("NON_NULL", "LIST"):
            t = t.get("ofType")
        return (t or {}).get("name")
    d = gql("query{__schema{queryType{fields{name type{kind name ofType{kind name ofType{kind name}}}}}}}")
    for f in d["data"]["__schema"]["queryType"]["fields"]:
        tn = unwrap(f["type"])
        print("QUERY", f["name"], "->", tn, flush=True)
        if f["name"] in ("productOfferV2", "listItemFeeds", "getItemFeedData", "shopeeOfferV2", "shopOfferV2") and tn:
            d2 = gql('query{__type(name:"%s"){fields{name type{kind name ofType{kind name ofType{kind name}}}}}}' % tn)
            for g in ((d2.get("data") or {}).get("__type") or {}).get("fields") or []:
                gn = unwrap(g["type"])
                print("  FIELD", g["name"], "->", gn, flush=True)
                if gn and gn not in ("String", "Int", "Float", "Boolean", "ID"):
                    d3 = gql('query{__type(name:"%s"){fields{name}}}' % gn)
                    fs = ((d3.get("data") or {}).get("__type") or {}).get("fields") or []
                    print("    SUB", gn, [x["name"] for x in fs], flush=True)
                time.sleep(0.3)
    raise SystemExit

# 1) introspeccao: quais queries existem (procurar categoria)
tree = {}
try:
    d = gql("query{__schema{queryType{fields{name}}}}")
    nomes = [f["name"] for f in d["data"]["__schema"]["queryType"]["fields"]]
    print("queries disponiveis:", nomes, flush=True)
except Exception as e:
    nomes = []
    print("introspeccao falhou:", str(e)[:120], flush=True)

cat_query = next((n for n in nomes if "ategor" in n), None)
print("query de categoria escolhida:", cat_query, flush=True)

# 2) arvore id->nome (se houver query de categoria)
if cat_query:
    for fields in ("{nodes{catId catName parentCatId}}", "{catId catName parentCatId}",
                   "{categoryId categoryName parentId}", "{id name parentId}"):
        try:
            d = gql("query{%s%s}" % (cat_query, fields))
            data = (d.get("data") or {}).get(cat_query)
            if data:
                nodes = data.get("nodes") if isinstance(data, dict) else data
                for c in (nodes or []):
                    cid = c.get("catId") or c.get("categoryId") or c.get("id")
                    nm = c.get("catName") or c.get("categoryName") or c.get("name")
                    pr = c.get("parentCatId") or c.get("parentId")
                    if cid and nm:
                        tree[str(cid)] = {"nome": nm, "parent": str(pr) if pr else None}
                if tree:
                    print("arvore:", len(tree), "categorias", flush=True)
                    break
        except Exception as e:
            print("tentativa arvore falhou:", fields[:30], str(e)[:100], flush=True)
        time.sleep(0.5)

json.dump(tree, open("data/vitrine_cat_tree.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# 3) productCatIds por item
rows = list(csv.DictReader(open("data/vitrine_cat_input.csv", encoding="utf-8")))
out = open("data/vitrine_categorias.csv", "w", encoding="utf-8", newline="")
w = csv.writer(out)
w.writerow(["link_afiliado", "categoria_nivel1", "categoria_nivel2", "cat_ids"])

tem_catids = None  # descobre na 1a chamada
ok = fail = 0
for i, r in enumerate(rows):
    shop, item, link = r["shop_id"], r["item_id"], r["link_afiliado"]
    catids = None
    qs = []
    if tem_catids is not False:
        qs.append('query{productOfferV2(itemId:%s,shopId:%s){nodes{productName productCatIds}}}' % (item, shop))
    qs.append('query{productOfferV2(itemId:%s,shopId:%s){nodes{productName}}}' % (item, shop))
    for q in qs:
        for t in range(3):
            try:
                d = gql(q)
                if d.get("errors") and "productCatIds" in q:
                    print("productCatIds nao existe, fallback", flush=True)
                    tem_catids = False
                    break
                nodes = (((d.get("data") or {}).get("productOfferV2") or {}).get("nodes")) or []
                if nodes:
                    if "productCatIds" in q:
                        tem_catids = True
                        catids = nodes[0].get("productCatIds")
                    else:
                        catids = []
                    break
                if not d.get("errors"):
                    catids = []
                    break
            except Exception as e:
                print("retry", i, str(e)[:80], flush=True)
                time.sleep(3)
        if catids is not None or tem_catids is False:
            break
        time.sleep(0.5)
    if catids:
        ids = [str(c) for c in catids]
        nomes = [tree.get(c, {}).get("nome", c) for c in ids]
        n1 = nomes[0] if nomes else ""
        n2 = nomes[1] if len(nomes) > 1 else ""
        w.writerow([link, n1, n2, "|".join(ids)])
        ok += 1
    else:
        w.writerow([link, "", "", "ERRO" if catids is None else ""])
        if catids is None:
            fail += 1
        else:
            ok += 1  # produto sem categoria retornada
    if i % 50 == 0:
        print("progresso", i, "ok", ok, "fail", fail, flush=True)
    time.sleep(1)

out.close()
print("FIM ok", ok, "fail", fail, "productCatIds:", tem_catids, flush=True)
