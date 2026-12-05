import sys,time,json,hashlib,urllib.request,glob
d=glob.glob('/home/sandbox/.vault/shopee-open-api*')[0]
app=open(d+'/username').read().strip();sec=open(d+'/password').read().strip()
def q(query):
    p=json.dumps({"query":query},separators=(',',':'));ts=str(int(time.time()))
    sig=hashlib.sha256((app+ts+p+sec).encode()).hexdigest()
    req=urllib.request.Request('https://open-api.affiliate.shopee.com.br/graphql',p.encode(),{'Content-Type':'application/json','Authorization':f'SHA256 Credential={app}, Timestamp={ts}, Signature={sig}'})
    try:return json.load(urllib.request.urlopen(req,timeout=25))
    except urllib.error.HTTPError as e:return json.loads(e.read().decode())
if __name__=='__main__':
    print(json.dumps(q(sys.argv[1]),ensure_ascii=False)[:int(sys.argv[2]) if len(sys.argv)>2 else 3000])
