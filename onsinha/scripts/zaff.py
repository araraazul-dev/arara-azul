import re,html,subprocess,sys,urllib.parse
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36'
def zs(q):
    u='https://www.zaffari.com.br/'+urllib.parse.quote(q)+'?_q='+urllib.parse.quote(q)+'&map=ft'
    h=subprocess.run(['google-chrome','--headless','--no-sandbox','--disable-gpu','--user-agent='+UA,'--virtual-time-budget=15000','--dump-dom',u],capture_output=True,text=True,timeout=90).stdout
    t=re.sub(r'\s+',' ',html.unescape(re.sub(r'<script.*?</script>|<style.*?</style>|<[^>]+>',' ',h,flags=re.S)))
    i=t.find('Produtos Filtrar'); j=t.find('Institucional Home')
    seg=t[i:j]
    return [(m.group(1).strip(),m.group(2)) for m in re.finditer(r'(.+?) R\$ ([\d.,]+) Adicionar R\$ [\d.,]+ / ?\w+',seg)]
if __name__=='__main__':
    for n,p in zs(' '.join(sys.argv[1:])): print(p,'|',n[-110:])
