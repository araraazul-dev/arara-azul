import sys,json,urllib.request,urllib.parse
tok=open(sys.argv[1]).read().strip(); text=open(sys.argv[2]).read().strip(); rep=sys.argv[3] if len(sys.argv)>3 else None
chat=int(__import__('os').environ['CHAT'])
p={'chat_id':chat,'text':text}
if chat==-5387656596: p['disable_notification']='true'  # MUTADO SEMPRE (62074600)
if rep: p['reply_parameters']=json.dumps({'message_id':int(rep),'allow_sending_without_reply':True})
d=json.load(urllib.request.urlopen('https://api.telegram.org/bot%s/sendMessage'%tok,urllib.parse.urlencode(p).encode(),timeout=30))
print(d.get('ok'),d.get('result',{}).get('message_id'))
