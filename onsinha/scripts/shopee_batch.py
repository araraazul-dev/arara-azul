import sys,time,json,hashlib,urllib.request,urllib.parse,glob,os,re
d=glob.glob('/home/sandbox/.vault/shopee-open-api*')[0]
app=open(d+'/username').read().strip();sec=open(d+'/password').read().strip()
urls=[l.strip() for l in open('/downloads/shopee_urls-62baea67.txt') if l.strip()]
OUT='/downloads/state/shopee_map.json'
res=json.load(open(OUT)) if os.path.exists(OUT) else {}
class NR(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*a,**k):return None
op=urllib.request.build_opener(NR)
def resolve(u):
    for _ in range(6):
        if re.match(r'https?://(www\.)?shopee\.com\.br/',u):return u
        try:
            r=op.open(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=12);return u
        except urllib.error.HTTPError as e:
            loc=e.headers.get('Location')
            if loc and e.code in(301,302,303,307,308):u=urllib.parse.urljoin(u,loc);continue
            return u
        except Exception:return u
    return u
def clean(u):
    p=urllib.parse.urlsplit(u)
    return urllib.parse.urlunsplit((p.scheme,p.netloc,p.path,'',''))
def gen(u):
    q='mutation{generateShortLink(input:{originUrl:%s}){shortLink}}'%json.dumps(u)
    p=json.dumps({"query":q},separators=(',',':'));ts=str(int(time.time()))
    sig=hashlib.sha256((app+ts+p+sec).encode()).hexdigest()
    req=urllib.request.Request('https://open-api.affiliate.shopee.com.br/graphql',p.encode(),{'Content-Type':'application/json','Authorization':f'SHA256 Credential={app}, Timestamp={ts}, Signature={sig}'})
    return json.load(urllib.request.urlopen(req,timeout=20))
from concurrent.futures import ThreadPoolExecutor
import threading
lock=threading.Lock()
def work(u):
    if u in res and res[u].get('link'):return
    try:
        f=clean(resolve(u))
        if not re.match(r'https?://(www\.)?shopee\.com\.br/',f):out={'err':'nao resolve p/ shopee','final':f[:100]}
        else:
            r=gen(f);l=(((r.get('data') or {}).get('generateShortLink')) or {}).get('shortLink')
            out={'link':l,'final':f} if l else {'err':json.dumps(r.get('errors'))[:150],'final':f}
    except Exception as e:out={'err':str(e)[:120]}
    res[u]=out
t0=time.time()
todo=[u for u in urls if not (u in res and (res[u].get('link') or 'nao resolve' in res[u].get('err','')))]
ex=ThreadPoolExecutor(8)
futs=[ex.submit(work,u) for u in todo]
for f in futs:
    try:f.result(timeout=max(1,float(sys.argv[1])-(time.time()-t0)))
    except Exception:break
ex.shutdown(wait=False,cancel_futures=True)
json.dump(res,open(OUT,'w'),ensure_ascii=False)
ok=sum(1 for v in res.values() if v.get('link'));print('done',len(res),'ok',ok,'fail',len(res)-ok,'of',len(urls))
