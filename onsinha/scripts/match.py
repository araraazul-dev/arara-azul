import json,re,sys,unicodedata
from concurrent.futures import ThreadPoolExecutor
import amz
def norm(s): return unicodedata.normalize('NFKD',s.lower()).encode('ascii','ignore').decode()
def size(s):
    m=re.search(r'(\d+(?:[.,]\d+)?)\s?(kg|g|ml|l|litros?|lt)\b',norm(s))
    if not m: return None
    v=float(m.group(1).replace(',','.'));u=m.group(2)
    if u=='kg': v*=1000
    elif u in('l','lt') or u.startswith('litro'): v*=1000
    return round(v)
def job(x):
    z=size(x['name']);bw=norm(x['brand'] or x['name']).split()[0] if (x.get('brand') or x['name']) else ''
    res=None
    for q in (x['name'],):
        if not q: continue
        try: r=amz.search(q,8)
        except Exception: r=[]
        for a,t,p in r:
            if not t or not p: continue
            if z and size(t)!=z: continue
            if bw and bw not in norm(t): continue
            res=(a,t,p);break
        if res: break
    return x,res
if __name__=='__main__':
    import os,time
    items=json.load(open(sys.argv[1])); outp=sys.argv[2]
    done=set()
    if os.path.exists(outp): done={json.loads(l)['k'] for l in open(outp)}
    todo=[x for x in items if (x['ean'] or x['name']) not in done]
    t0=time.time()
    def w(x):
        if time.time()-t0>95: return
        x,r=job(x)
        open(outp,'a').write(json.dumps({'k':x['ean'] or x['name'],**x,'amz':r},ensure_ascii=False)+'\n')
    with ThreadPoolExecutor(3) as ex: list(ex.map(w,todo))
    print(len(todo),'left before; done now',sum(1 for _ in open(outp)))
