# uso: tools vault write-file (password e username do item "Shopee Open API (afiliado)") na caixa tools; depois: python3 shopee_link.py URL...; shred dos arquivos ao fim
import sys,time,json,hashlib,urllib.request,glob
d=glob.glob('/home/sandbox/.vault/shopee-open-api*')[0]
app=open(d+'/username').read().strip();sec=open(d+'/password').read().strip()
for u in sys.argv[1:]:
    q='mutation{generateShortLink(input:{originUrl:%s}){shortLink}}'%json.dumps(u)
    p=json.dumps({"query":q},separators=(',',':'));ts=str(int(time.time()))
    sig=hashlib.sha256((app+ts+p+sec).encode()).hexdigest()
    req=urllib.request.Request('https://open-api.affiliate.shopee.com.br/graphql',p.encode(),{'Content-Type':'application/json','Authorization':f'SHA256 Credential={app}, Timestamp={ts}, Signature={sig}'})
    try:print(u[:60],json.load(urllib.request.urlopen(req,timeout=20)))
    except Exception as e:print('ERR',e)
