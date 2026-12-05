import csv,json,subprocess,glob,os,sys,datetime
T=open('/home/sandbox/.vault/onsinhabot-36aeba/password').read().strip();CHAT='-1005612336690'
f=sorted(glob.glob('/downloads/state/v2/titulos_hoje_*.csv'))[-1]
log='/downloads/state/apagados_por_ela.jsonl'
known={json.loads(l)['msg_id'] for l in open(log)} if os.path.exists(log) else set()
mine=set(l.strip() for l in open('/downloads/state/apagados_por_mim.txt')) if os.path.exists('/downloads/state/apagados_por_mim.txt') else set()
new=[]
for r in csv.DictReader(open(f)):
    i=r['msg_id']
    if i in known or i in mine: continue
    out=subprocess.run(['curl','-s','-m','15','-X','POST',f'https://api.telegram.org/bot{T}/editMessageReplyMarkup','--form-string',f'chat_id={CHAT}','--form-string',f'message_id={i}'],capture_output=True,text=True).stdout
    import time
    time.sleep(0.6)
    try:d=json.loads(out)
    except Exception:print('?vazio',i);continue
    if d.get('error_code')==429:
        time.sleep(int(d.get('parameters',{}).get('retry_after',5))+1);print('?429 pulado',i);continue
    desc=d.get('description','')
    if 'not found' in desc.lower():
        row={'msg_id':i,'topico':r['topico'],'titulo':r['titulo'],'marketplace':r['marketplace'],'preco':r['preco_post'],'ref':r['ref_preco'],'origem_ref':r['origem_ref'],'detectado_em':datetime.datetime.utcnow().isoformat()+'Z'}
        open(log,'a').write(json.dumps(row,ensure_ascii=False)+'\n');new.append(row)
    elif 'not modified' not in desc.lower() and d.get('ok') is not True: print('?',i,desc[:80])
print(json.dumps(new,ensure_ascii=False))
