import sys,json
sys.argv=[sys.argv[0]]+sys.argv[1:]
exec(open('/downloads/state/tg.py').read().split("if sys.argv[1]=='edit'")[0])
def edit_html(mid,cap):
    r=api('editMessageCaption',{'chat_id':CHAT,'message_id':mid,'caption':cap,'parse_mode':'HTML'})
    return r.get('ok'),r.get('description'),[(e['type'],e.get('url','')[:40],e['offset'],e['length']) for e in r.get('result',{}).get('caption_entities',[])],r.get('result',{}).get('caption')
