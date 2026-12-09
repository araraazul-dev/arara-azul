import sys,json,subprocess
sys.path.insert(0,'/downloads/state')
from lint import check
if sys.argv[1] in ('send','sendid','edit','media'):check(sys.argv[3] if sys.argv[1] in ('send','sendid','edit') else sys.argv[4])
import hashlib,os,re
def _dedupe_envio(cap):
    """ULTIMO passo antes de enviar ao grupo (regra dela 07/12, 74652409): duplicado nunca vai.
    Chaves: ASIN, MLB, link curto (shopee/meli.la/s.click), AliExpress item, titulo. Ledger gravado ANTES do envio."""
    ks=[]
    for u in re.findall(r'href="([^"]+)"',cap):
        m=re.search(r'/(?:dp|gp/product)/([A-Z0-9]{10})',u)
        if m: ks.append('A:'+m.group(1))
        m=re.search(r'MLB-?(\d{6,})',u)
        if m: ks.append('MLB:'+m.group(1))
        m=re.search(r'aliexpress\.com/item/(\d+)',u)
        if m: ks.append('AE:'+m.group(1))
        if re.search(r'(s\.shopee\.com\.br|meli\.la|s\.click\.aliexpress\.com)/',u): ks.append('L:'+u.split('?')[0])
    ls=re.sub(r'<[^>]+>','',cap).split('\n')
    if len(ls)>1: ks.append('T:'+ls[0].strip().lower()+'|'+ls[1].strip().lower())
    p='/downloads/state/v2/ledger_envio_'+__import__('datetime').date.today().isoformat()+'.txt'
    led=set(open(p).read().split('\n')) if os.path.exists(p) else set()
    hit=[k for k in ks if k in led]
    if hit:
        print('BLOQUEADO: duplicado (ja enviado hoje):',hit[:2]);sys.exit(1)
    open(p,'a').write('\n'.join(ks)+'\n')
if sys.argv[1] in ('send','sendid') and not os.environ.get('ALLOW_DUP'):
    _dedupe_envio(sys.argv[3])
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import reacoes
if sys.argv[1] in ('send','media') and not os.environ.get('ALLOW_NOONCA'):
    _f=sys.argv[2] if sys.argv[1]=='send' else sys.argv[3]
    _h=hashlib.sha1(open(_f,'rb').read()).hexdigest()
    if _h not in open('/downloads/state/onca_ok.txt').read().split():
        print('BLOQUEADO: foto não passou pelo recorte com fundo de onça (cut4)');sys.exit(1)
T=open('/home/sandbox/.vault/onsinhabot-36aeba/password').read().strip()
CHAT=os.environ.get('TG_CHAT') or '-1005612336690'  # comprado: TG_CHAT=-1003446787229 (onsa pintada); favorito: default (promoções)
def api(m,data,files=None):
    c=['curl','-s','-m','25','-X','POST',f'https://api.telegram.org/bot{T}/{m}']
    for k,v in data.items(): c+=['--form-string',f'{k}={v}']
    if files:
        for k,v in files.items(): c+=['-F',f'{k}=@{v}']
    import time
    for _t in range(5):
        c2=list(c);c2[3]='60'
        o=subprocess.run(c2,capture_output=True,text=True).stdout
        try:r=json.loads(o)
        except Exception:
            time.sleep(3);continue
        if r.get('error_code')==429:
            time.sleep(int(r.get('parameters',{}).get('retry_after',5))+1);continue
        return r
    return {'ok':False,'description':'sem resposta do Telegram (timeout/429)'}
if sys.argv[1]=='delete':
    print(api('deleteMessage',{'chat_id':CHAT,'message_id':sys.argv[2]}))
if sys.argv[1]=='edit':
    r=api('editMessageCaption',{'chat_id':CHAT,'message_id':sys.argv[2],'caption':sys.argv[3],'parse_mode':'HTML'})
    print(r.get('ok'),r.get('description'),[e['type'] for e in r.get('result',{}).get('caption_entities',[])] if r.get('ok') else '')
    if r.get('ok'): print('reacoes',reacoes.ao_postar(int(sys.argv[2]),sys.argv[3]))
elif sys.argv[1]=='sendid':
    r=api('sendPhoto',{'chat_id':CHAT,'message_thread_id':sys.argv[4],'caption':sys.argv[3],'parse_mode':'HTML','disable_notification':'true','photo':sys.argv[2]})
    print(r.get('ok'),r.get('result',{}).get('message_id'),r.get('description'))
    if r.get('ok'): print('reacoes',reacoes.ao_postar(r['result']['message_id'],sys.argv[3]))
elif sys.argv[1]=='send':
    r=api('sendPhoto',{'chat_id':CHAT,'message_thread_id':sys.argv[4],'caption':sys.argv[3],'parse_mode':'HTML','disable_notification':'true'},{'photo':sys.argv[2]})
    print(r.get('ok'),r.get('result',{}).get('message_id'),r.get('description'),[(e['type'],e.get('url','')[:45],e['offset'],e['length']) for e in r.get('result',{}).get('caption_entities',[])])
    if r.get('ok'): print('reacoes',reacoes.ao_postar(r['result']['message_id'],sys.argv[3]))
    if r.get('ok'): open('/downloads/state/file_ids.jsonl','a').write(json.dumps({'id':r['result']['message_id'],'file':sys.argv[2],'file_id':r['result']['photo'][-1]['file_id']})+'\n')
if sys.argv[1]=='media':
    m=json.dumps({'type':'photo','media':'attach://f','caption':sys.argv[4],'parse_mode':'HTML'})
    r=api('editMessageMedia',{'chat_id':CHAT,'message_id':sys.argv[2],'media':m},{'f':sys.argv[3]})
    print(r.get('ok'),r.get('description'),r.get('result',{}).get('caption'))
    if r.get('ok'): print('reacoes',reacoes.ao_postar(int(sys.argv[2]),sys.argv[4]))
    if r.get('ok'): open('/downloads/state/file_ids.jsonl','a').write(json.dumps({'id':int(sys.argv[2]),'file':sys.argv[3],'file_id':r['result']['photo'][-1]['file_id']})+'\n')
