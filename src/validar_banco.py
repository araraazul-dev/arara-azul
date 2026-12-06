"""Validação do banco de imagens dentro do @onsinhabot (chat da Maitê: 7880647130).
Regra: nada entra aprovado antes de ela validar. Ela só vê o que NÃO está aprovado, com a razão em português simples.
Uso (token do cofre, nunca no código): TOKEN_FILE=/caminho python src/validar_banco.py enviar|processar|reprovadas
  enviar     manda cada foto pendente ainda não enviada, com botões ✅ Aprovar / ❌ Reprovar
  processar  lê os toques nos botões (getUpdates, callback_query) e grava no banco (aprovada/reprovada)
  reprovadas lista o que ela reprovou, com o motivo
Estado em data/banco_imagens/validacao.json (offset + fotos já enviadas)."""
import json,os,sys,hashlib,uuid,urllib.request,urllib.parse
sys.path.insert(0,os.path.dirname(__file__))
import banco_imagens as B
CHAT=7880647130
ST=os.path.join(B.D,'validacao.json')
def _tok(): return open(os.environ.get('TOKEN_FILE') or sys.argv[2]).read().strip()
def _st():
    return json.load(open(ST)) if os.path.exists(ST) else {'offset':None,'enviadas':{}}
def _sv(s): json.dump(s,open(ST,'w'),indent=1)
def cid(arq): return hashlib.sha1(arq.encode()).hexdigest()[:10]
def api(m,dados=None,arquivo=None):
    u='https://api.telegram.org/bot%s/%s'%(_tok(),m)
    if arquivo:
        b=uuid.uuid4().hex;corpo=b''
        for k,v in dados.items(): corpo+=('--%s\r\nContent-Disposition: form-data; name="%s"\r\n\r\n%s\r\n'%(b,k,v)).encode()
        corpo+=('--%s\r\nContent-Disposition: form-data; name="photo"; filename="f.jpg"\r\nContent-Type: image/jpeg\r\n\r\n'%b).encode()+open(arquivo,'rb').read()+('\r\n--%s--\r\n'%b).encode()
        r=urllib.request.Request(u,corpo,{'Content-Type':'multipart/form-data; boundary='+b})
    else: r=urllib.request.Request(u,urllib.parse.urlencode(dados or {}).encode())
    return json.load(urllib.request.urlopen(r,timeout=60))
def legenda(v):
    return ('Foto nova para você validar: %s\n\nPor que está aqui: ainda não foi aprovada. Nada entra no banco como aprovado antes de você ver.\n'
            'Se aprovar, a foto passa a ser reusada nos próximos posts. Se reprovar, ela não é usada e será refeita.')%v['titulo']
def enviar():
    s=_st();n=0
    for arq,v in sorted(B.nao_aprovadas().items()):
        if v.get('status')!='pendente' or arq in s['enviadas']: continue
        kb={'inline_keyboard':[[{'text':'✅ Aprovar','callback_data':'ok:'+cid(arq)},{'text':'❌ Reprovar','callback_data':'no:'+cid(arq)}]]}
        d=api('sendPhoto',{'chat_id':CHAT,'caption':legenda(v),'reply_markup':json.dumps(kb)},os.path.join(B.D,arq))
        s['enviadas'][arq]=d['result']['message_id'];_sv(s);n+=1
    print('enviadas',n)
def processar():
    s=_st();q={'timeout':0,'allowed_updates':json.dumps(['callback_query'])}
    if s['offset']: q['offset']=s['offset']
    d=api('getUpdates',q)
    por={cid(a):a for a in B.nao_aprovadas()}|{cid(a):a for a in s['enviadas']}
    for u in d['result']:
        s['offset']=u['update_id']+1;c=u.get('callback_query')
        if not c or c['from']['id']!=CHAT: continue  # só a Maitê decide
        acao,_,k=(c.get('data') or '').partition(':');arq=por.get(k)
        if acao not in('ok','no') or not arq: continue
        if acao=='ok': B.aprovar_arquivo(arq);t='✅ Aprovada. Entrou no banco.'
        else: B.reprovar(arq,'reprovada pela Maitê, será refeita');t='❌ Reprovada. Não será usada e vai ser refeita.'
        m=c['message']
        api('answerCallbackQuery',{'callback_query_id':c['id'],'text':t})
        api('editMessageCaption',{'chat_id':CHAT,'message_id':m['message_id'],'caption':t+'\n'+B.nao_aprovadas().get(arq,{}).get('titulo','') if acao=='no' else t,'reply_markup':json.dumps({'inline_keyboard':[]})})
        print(acao,arq)
    _sv(s)
def reprovadas():
    r=[v for v in B.nao_aprovadas().values() if v.get('status')=='reprovada']
    tx='\n'.join('• %s: %s'%(v['titulo'],v.get('motivo','reprovada')) for v in {v['arquivo']:v for v in r}.values()) or 'Nenhuma reprovada.'
    api('sendMessage',{'chat_id':CHAT,'text':tx});print(tx)
if __name__=='__main__': {'enviar':enviar,'processar':processar,'reprovadas':reprovadas}[sys.argv[1]]()
