import sys,json,time
sys.argv=['x']
sys.path.insert(0,'/downloads/state')
from editm import *
PRIV='7880647130'
import subprocess as _sp
_api=api
def api(m,d,files=None):
    for t in range(3):
        try: return _api(m,d,files)
        except Exception: time.sleep(2)
    return {'ok':False,'description':'sem resposta (rede)'}
def u16(s): return len(s.encode('utf-16-le'))//2
def one(mid,dry=False):
    f=api('forwardMessage',{'chat_id':PRIV,'from_chat_id':CHAT,'message_id':mid,'disable_notification':'true'})
    if not f.get('ok'): return mid,'forward falhou',f.get('description')
    m=f['result']; fid=m['message_id']
    for t in range(4):
        d=api('deleteMessage',{'chat_id':PRIV,'message_id':fid})
        if d.get('ok'): break
        time.sleep(2)
    else: print('AVISO: forward',fid,'não apagado do privado')
    cap=m.get('caption'); ents=m.get('caption_entities',[])
    if not cap: return mid,'sem legenda',None
    lines=cap.split('\n'); last=lines[-1]
    if not any(k in last for k in ('amazon','mercado livre','shopee')): return mid,'última linha não é marketplace',last
    links=[e['url'] for e in ents if e['type']=='text_link']
    if not links: return mid,'sem link no título',None
    off=u16(cap[:len(cap)-len(last)]); ln=u16(last)
    if any(e['type']=='text_link' and e['offset']==off for e in ents):
        st=[e for e in ents if e['type']=='strikethrough'];lk=[e for e in ents if e['type']=='text_link']
        bad=[e for e in lk if any(e['offset']<q['offset']+q['length'] and q['offset']<e['offset']+e['length'] for q in st)]
        ok=len(lk)==3 and len({e['url'] for e in lk})==1 and not bad
        return mid,'ok (já tinha)' if ok else 'VERIFICAR',(len(lk),len(bad))
    tl=[e for e in ents if e['type']=='text_link' and e['offset']==0]
    url=(tl[0] if tl else {'url':links[0]})['url']
    new=ents+[{'type':'text_link','offset':off,'length':ln,'url':url}]
    if dry: return mid,'dry',url
    r=api('editMessageCaption',{'chat_id':CHAT,'message_id':mid,'caption':cap,'caption_entities':json.dumps(new)})
    if not r.get('ok'): return mid,'edição falhou',r.get('description')
    rc=r['result']; re_=rc.get('caption_entities',[])
    # verificação: legenda igual, 3 links iguais, nenhum no tachado
    st=[e for e in re_ if e['type']=='strikethrough']
    lk=[e for e in re_ if e['type']=='text_link']
    bad=[e for e in lk if any(e['offset']<s['offset']+s['length'] and s['offset']<e['offset']+e['length'] for s in st)]
    ok=rc.get('caption')==cap and len(lk)==3 and len({e['url'] for e in lk})==1 and not bad
    return mid,'ok' if ok else 'VERIFICAR',(len(lk),len(bad),url[:40])
if __name__=='__main__':
    ids=[int(x) for x in open('/tmp/ids.txt').read().split()]
    for i in ids:
        print(one(i)); time.sleep(1.2)
