import csv,re,sys,time,json,unicodedata
sys.path.insert(0,'/downloads/state')
from shopee_q import q
def norm(s):
    s=unicodedata.normalize('NFD',s.lower());s=''.join(c for c in s if unicodedata.category(c)!='Mn');return re.sub(r'[^a-z0-9 ,.]',' ',s)
def size(s):
    m=re.search(r'(\d+(?:[.,]\d+)?)\s*(kg|g|ml|l|un|unidades)\b',norm(s))
    if not m:return None
    v=float(m.group(1).replace(',','.'));u=m.group(2)
    if u=='kg':v*=1000;u='g'
    if u=='l':v*=1000;u='ml'
    return (round(v),u)
rows=[x for x in csv.DictReader(open('comparativos/comparativos.csv')) if x['loja']=='Zaffari' and any(k in x['categoria'] for k in sys.argv[4].split(','))]
start=int(sys.argv[1]);end=int(sys.argv[2]);out=open('sweep_out.jsonl','a');t0=time.time()
for x in rows[start:end]:
    if time.time()-t0>int(sys.argv[3]):break
    kw=re.sub(r'[^\w ]',' ',x['produto'])
    try:r=q('{ productOfferV2(keyword:"%s",sortType:5,limit:10){nodes{itemId productName price offerLink shopName}} }'%kw)
    except Exception as e:continue
    nodes=(r.get('data') or {}).get('productOfferV2',{}).get('nodes',[]) or []
    sz=size(x['produto']);br=norm(x['marca']).strip();ref=float(x['preco_lista'])
    for n in nodes:
        nn=norm(n['productName'])
        if br and br.split()[0] in nn and sz and size(n['productName'])==sz and not re.search(r'kit|combo|\d+\s*x|c/\d|caixa|pack|fardo',nn):
            p=float(n['price'])
            if p<ref*0.9:out.write(json.dumps({'ref':ref,'prod':x['produto'],'cat':x['categoria'],'shopee':p,'name':n['productName'],'id':n['itemId'],'link':n['offerLink'],'shop':n['shopName'],'pct':round((1-p/ref)*100,1)},ensure_ascii=False)+'\n');out.flush()
    time.sleep(0.25)
print('done',start,end,time.time()-t0)
