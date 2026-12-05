import sys,json,os,urllib.request,urllib.parse
tok=open(sys.argv[1]).read().strip()
CHS=(-5527143581,-5387656596)
OFF='/downloads/tg/offset'
off=int(open(OFF).read()) if os.path.exists(OFF) else None
q={'timeout':int(sys.argv[2]) if len(sys.argv)>2 else 0,'allowed_updates':json.dumps(['message','edited_message','my_chat_member'])}
if off: q['offset']=off
d=json.load(urllib.request.urlopen('https://api.telegram.org/bot%s/getUpdates?%s'%(tok,urllib.parse.urlencode(q)),timeout=60))
mx=None
for u in d['result']:
    mx=u['update_id']
    m=u.get('message') or u.get('edited_message')
    if not m or m['chat']['id'] not in CHS or m.get('from',{}).get('is_bot'): continue
    kind='audio/voz' if ('voice' in m or 'audio' in m) else ('foto' if 'photo' in m else 'texto')
    print(json.dumps({'chat':m['chat']['id'],'update':u['update_id'],'message_id':m['message_id'],'from':m.get('from',{}).get('first_name'),'kind':kind,'edited':'edited_message' in u,'reply_to':(m.get('reply_to_message') or {}).get('message_id'),'file_id':(m.get('voice') or m.get('audio') or {}).get('file_id') or (m.get('photo') or [{}])[-1].get('file_id'),'text':m.get('text') or m.get('caption') or '','date':m['date']},ensure_ascii=False))
if mx is not None: open(OFF,'w').write(str(mx+1))
print('done',len(d['result']))
