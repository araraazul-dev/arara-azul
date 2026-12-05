import json,csv,time,hashlib,urllib.request,glob,re,sys
from concurrent.futures import ThreadPoolExecutor
d=glob.glob('/home/sandbox/.vault/shopee-open-api*')[0]
app=open(d+'/username').read().strip();sec=open(d+'/password').read().strip()
rows=list(csv.DictReader(open('/downloads/compras_reais_shopee_431-cf340193.csv')))
def gen(u):
    q='mutation{generateShortLink(input:{originUrl:%s}){shortLink}}'%json.dumps(u)
    p=json.dumps({"query":q},separators=(',',':'));ts=str(int(time.time()))
    sig=hashlib.sha256((app+ts+p+sec).encode()).hexdigest()
    req=urllib.request.Request('https://open-api.affiliate.shopee.com.br/graphql',p.encode(),{'Content-Type':'application/json','Authorization':f'SHA256 Credential={app}, Timestamp={ts}, Signature={sig}'})
    return json.load(urllib.request.urlopen(req,timeout=20))
import os
cache={}
if os.path.exists('/downloads/state/links_afiliada_431.csv'):
    for x in csv.DictReader(open('/downloads/state/links_afiliada_431.csv')):
        if x['link_s_shopee']:cache[x['url_produto']]=(x['link_s_shopee'],'')
T0=time.time()
def work(u):
    if u in cache or time.time()-T0>float(sys.argv[1]):return
    try:
        time.sleep(0.8);r=gen(u)
        if 'Rate limit' in json.dumps(r.get('errors')):time.sleep(3);r=gen(u)
        l=(((r.get('data') or {}).get('generateShortLink')) or {}).get('shortLink')
        cache[u]=(l,'' if l else json.dumps(r.get('errors'))[:120])
    except Exception as e:cache[u]=(None,str(e)[:100])
urls=sorted({r['url_produto'] for r in rows})
print(len(urls),'urls unicas')
with ThreadPoolExecutor(1) as ex:list(ex.map(work,urls))
w=csv.writer(open('/downloads/state/links_afiliada_431.csv','w',newline=''))
w.writerow(['produto','variacao','data','url_produto','link_s_shopee','erro'])
ok=0
for r in rows:
    l,e=cache.get(r['url_produto'],(None,'pendente'));ok+=bool(l)
    w.writerow([r['produto'][:120],r['variacao'],r['data'],r['url_produto'],l or '',e])
print('ok',ok,'falhas',len(rows)-ok)
