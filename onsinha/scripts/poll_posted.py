#!/usr/bin/env python3
# Leitor do data/posted.json do repo radar-promos (publico).
# O bot dela posta promos verificadas no grupo privado e grava cada uma aqui.
# A cada novidade: enfileira em /downloads/state/fila_grupo.jsonl para o fluxo
# link afiliado -> foto onca -> legenda -> agendamento no slot da categoria.
# Nunca consome nada do Telegram (getUpdates nao ve msgs do proprio bot).
import json, os, sys, time, urllib.request

URL='https://raw.githubusercontent.com/araraazul-dev/arara-azul/main/data/posted.json'
STATE='/downloads/state/fila_grupo.json'
FILA='/downloads/state/fila_grupo.jsonl'

def load():
    req=urllib.request.Request(URL, headers={'User-Agent':'onsinha-poller'})
    return json.loads(urllib.request.urlopen(req,timeout=30).read())

def key(item):
    for k in ('message_id','ref','id'):
        if item.get(k): return f'{k}:{item[k]}'
    return 'hash:'+json.dumps(item,sort_keys=True,ensure_ascii=False)

def main():
    try: st=json.load(open(STATE))
    except Exception: st={'seen':[]}
    try: items=load()
    except Exception as e:
        print(json.dumps({'erro':str(e)[:120]})); return
    if not isinstance(items,list): items=[items]
    novas=[]
    for it in items:
        k=key(it)
        if k in st['seen']: continue
        st['seen'].append(k)
        novas.append(it)
        with open(FILA,'a') as f:
            f.write(json.dumps({'ts_fila':time.strftime('%Y-%m-%dT%H:%M:%S'),'item':it},ensure_ascii=False)+'\n')
    st['seen']=st['seen'][-2000:]
    json.dump(st,open(STATE,'w'))
    print(json.dumps({'novas':len(novas),'total_lidas':len(items)},ensure_ascii=False))
    for it in novas:
        print(json.dumps(it,ensure_ascii=False)[:400])

if __name__=='__main__':
    main()
