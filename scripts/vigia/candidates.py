import re, sys, unicodedata
seen=set()
try:
    for l in open('/tmp/seen_products.txt', encoding='utf-8'):
        seen.add(l.strip())
except FileNotFoundError: pass
def norm(s):
    s=unicodedata.normalize('NFKD',s.lower())
    s=''.join(c for c in s if not unicodedata.combining(c))
    s=re.sub(r'[^a-z0-9 ]',' ',s)
    return ' '.join(s.split())[:60]
def num(x): return float(x.replace('.','').replace(',','.'))
out=[]
for line in open('/tmp/newrows_f.tsv', encoding='utf-8'):
    p=line.rstrip('\n').split('\t')
    if len(p)<5: continue
    canal,pid,ts,texto,link=p[0],p[1],p[2],p[3],p[4]
    disc=None
    m=re.search(r'\((\d{1,2})%\)',texto) or re.search(r'-\s?(\d{1,2})%',texto)
    if m: disc=int(m.group(1))
    if disc is None:
        m=re.search(r'[Dd][Ee]\s*:?\s*R?\$?\s?([\d.,]+)\s*\|?\s*[Pp][Oo][Rr]\s*:?\s*R?\$?\s?([\d.,]+)',texto)
        if m:
            try:
                d=num(m.group(1)); y=num(m.group(2))
                if d>y>0: disc=int(100*(d-y)/d)
            except: pass
    if disc is None or disc<30: continue
    key=norm(texto)
    if key in seen: continue
    seen.add(key)
    out.append(f"{canal}\t{pid}\t{disc}%\t{texto[:250]}\t{link}")
open('/tmp/seen_products.txt','a',encoding='utf-8').write('\n'.join(norm(l.split('\t')[3]) for l in open('/tmp/newrows_f.tsv',encoding='utf-8') if len(l.split('\t'))>=4)+'\n')
print(f"CANDIDATES {len(out)}")
for o in out: print(o)
