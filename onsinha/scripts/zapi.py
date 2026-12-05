import re,html,json,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36'
def get(path,a):
    u=f'https://www.zaffari.com.br/api/catalog_system/pub/products/search{path}?_from={a}&_to={a+49}'
    h=subprocess.run(['google-chrome','--headless','--no-sandbox','--disable-gpu','--user-agent='+UA,'--virtual-time-budget=8000','--dump-dom',u],capture_output=True,text=True,timeout=90).stdout
    m=re.search(r'<pre[^>]*>(.*)</pre>',h,re.S)
    try: return json.loads(html.unescape(m.group(1)))
    except Exception: return []
def crawl(path):
    out=[]
    for a in range(0,200,50):
        d=get(path,a)
        for p in d:
            it=p['items'][0];o=it['sellers'][0]['commertialOffer']
            if o['AvailableQuantity']<=0: continue
            out.append({'cat':path,'name':p['productName'],'brand':p.get('brand'),'list':o['ListPrice'],'ean':it.get('ean'),'link':p.get('link')})
        if len(d)<50: break
    return out
if __name__=='__main__':
    paths=[l.strip() for l in open(sys.argv[1]) if l.strip()]
    with ThreadPoolExecutor(6) as ex: res=list(ex.map(crawl,paths))
    allit={};
    for r in res:
        for x in r: allit[x['ean'] or x['name']]=x
    json.dump(list(allit.values()),open(sys.argv[2],'w'),ensure_ascii=False)
    print(len(allit),[ (p,len(r)) for p,r in zip(paths,res)])
