import re,html,subprocess,sys,json
from concurrent.futures import ThreadPoolExecutor
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36'
def page(path,n):
    u='https://www.zaffari.com.br'+path+('?page=%d'%n)
    h=subprocess.run(['google-chrome','--headless','--no-sandbox','--disable-gpu','--user-agent='+UA,'--virtual-time-budget=14000','--dump-dom',u],capture_output=True,text=True,timeout=100).stdout
    t=re.sub(r'\s+',' ',html.unescape(re.sub(r'<script.*?</script>|<style.*?</style>|<[^>]+>',' ',h,flags=re.S)))
    i=t.find(' Produtos '); j=t.find('Institucional Home')
    seg=t[i:j]
    items=[]
    for m in re.finditer(r'(.+?)((?: R\$ [\d.,]+){1,2}) Adicionar R\$ ([\d.,]+) / ?(\w+)',seg):
        name=m.group(1).strip(); name=re.sub(r'^.*?(Ordenar|Produtos|Mostrando|Carregar mais) ','',name)
        pr=re.findall(r'R\$ ([\d.,]+)',m.group(2))
        items.append({'cat':path,'name':name,'prices':pr,'unit':m.group(3)+'/'+m.group(4)})
    return items,seg[:80]
def crawl(path):
    out=[]
    for n in range(1,6):
        try: it,_=page(path,n)
        except Exception as e: break
        if not it: break
        names={x['name'] for x in out}
        new=[x for x in it if x['name'] not in names]
        if not new: break
        out+=new
        if len(it)<8: break
    return out
if __name__=='__main__':
    paths=json.load(open(sys.argv[1]))
    with ThreadPoolExecutor(6) as ex:
        res=list(ex.map(crawl,paths))
    allit=[x for r in res for x in r]
    json.dump(allit,open(sys.argv[2],'w'),ensure_ascii=False)
    print(len(allit))
