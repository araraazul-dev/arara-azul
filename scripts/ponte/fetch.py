import sys,json,urllib.request,urllib.parse
tok=open(sys.argv[1]).read().strip(); CH=-5527143581
def api(m,**p):
    return json.load(urllib.request.urlopen('https://api.telegram.org/bot%s/%s'%(tok,m),urllib.parse.urlencode(p).encode(),timeout=60))
for mid in sys.argv[2:]:
    r=api('forwardMessage',chat_id=CH,from_chat_id=CH,message_id=mid,disable_notification='true')
    if not r.get('ok'): print(mid,r); continue
    fm=r['result']; v=fm.get('voice') or fm.get('audio') or (fm.get('photo') or [None])[-1]
    api('deleteMessage',chat_id=CH,message_id=fm['message_id'])
    if not v: print(mid,'sem audio'); continue
    f=api('getFile',file_id=v['file_id'])['result']
    data=urllib.request.urlopen('https://api.telegram.org/file/bot%s/%s'%(tok,f['file_path']),timeout=60).read()
    out='/downloads/tg/audio_%s.ogg'%mid; open(out,'wb').write(data); print(mid,out,len(data),v.get('duration'))
