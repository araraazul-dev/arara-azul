import json,sys,urllib.request,urllib.parse
tok=open(sys.argv[1]).read().strip()
def api(m,url,body=None):
    data=json.dumps(body).encode() if body is not None else None
    req=urllib.request.Request(url,data=data,method=m,headers={'Authorization':'Bearer '+tok,'Accept':'application/vnd.github+json','User-Agent':'arara-azul-dispatch'})
    r=urllib.request.urlopen(req,timeout=30)
    return r.status,json.loads(r.read().decode() or '{}')
base='https://api.github.com/repos/araraazul-dev/arara-azul/actions/runs?per_page=5&status='
ativos=0
for st in ('in_progress','queued'):
    s,d=api('GET',base+st)
    ativos+=d.get('total_count',0)
if ativos:
    print('skip: %d run(s) ativa(s)'%ativos)
else:
    s,_=api('POST','https://api.github.com/repos/araraazul-dev/arara-azul/actions/workflows/curadoria.yml/dispatches',{'ref':'main'})
    print('dispatched' if s==204 else 'falhou: %s'%s)
