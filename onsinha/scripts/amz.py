import re,subprocess,sys,urllib.parse,html
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36'
def dom(u):
    return subprocess.run(['google-chrome','--headless','--no-sandbox','--disable-gpu','--user-agent='+UA,'--virtual-time-budget=8000','--dump-dom',u],capture_output=True,text=True,timeout=80).stdout
def search(q,n=14):
    h=dom('https://www.amazon.com.br/s?k='+urllib.parse.quote_plus(q))
    seen=set();out=[]
    for m in re.finditer(r'data-asin="(B[0-9A-Z]{9})"',h):
        a=m.group(1)
        if a in seen: continue
        seen.add(a);seg=h[m.start():m.start()+7000]
        t=re.search(r'<h2[^>]*>(.*?)</h2>',seg,re.S)
        t=html.unescape(re.sub('<[^>]+>','',t.group(1))).strip() if t else None
        p=re.search(r'a-price-whole">([\d.]+)<.*?a-price-fraction">(\d+)<',seg,re.S)
        p=f'{p.group(1)},{p.group(2)}' if p else None
        out.append((a,t and t[:100],p))
    return out[:n]
if __name__=='__main__':
    for r in search(' '.join(sys.argv[1:])): print(*r,sep=' | ')
