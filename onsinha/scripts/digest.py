#!/usr/bin/env python3
# Le o data/digest.json do repo radar-promos (posts do proximo turno, gravados
# pelo organizador) e monta/atualiza /downloads/state/agenda.json.
# Campos esperados por post: ts, message_id, titulo, texto_original, preco,
# preco_de, link_original, marketplace, veredito, topico, slot_horario, fonte.
# Tolerante a 2 formatos: {"turnos": {"manha": [...]}} ou lista plana com
# campo "turno" em cada item. 404 = organizador ainda nao gravou (ok).
import json, sys, time, urllib.request

URL='https://raw.githubusercontent.com/araraazul-dev/arara-azul/main/data/digest.json'
AGENDA='/downloads/state/agenda.json'
AGSTATE='/downloads/state/agenda_state.json'

def fetch():
    req=urllib.request.Request(URL, headers={'User-Agent':'onsinha-digest'})
    try:
        return json.loads(urllib.request.urlopen(req,timeout=30).read())
    except urllib.error.HTTPError as e:
        if e.code==404: return None
        raise

def iter_posts(d):
    # aceita {"turnos": {nome: [posts]}}, {nome: [posts]} ou lista plana
    if isinstance(d, list):
        for p in d: yield p.get('turno'), p
    elif isinstance(d, dict):
        grupos = d.get('turnos', d)
        for nome, posts in grupos.items():
            if not isinstance(posts, list): continue
            for p in posts:
                p.setdefault('turno', nome)
                yield nome, p

def key(p):
    return str(p.get('message_id') or p.get('ref') or hash(json.dumps(p,sort_keys=True,ensure_ascii=False)))

def main():
    turno_arg = sys.argv[1] if len(sys.argv)>1 else None
    d = fetch()
    if d is None:
        print(json.dumps({'digest':'ausente'})); return
    try: agenda=json.load(open(AGENDA))
    except Exception: agenda={}
    novos=0; pulados=[]
    for turno,p in iter_posts(d):
        if turno_arg and turno and turno!=turno_arg: continue
        k=key(p)
        if k in agenda: continue
        if p.get('veredito') not in (None,'ok','aprovado','aprovado_instantaneo','aprovado_analisado'):
            pulados.append({'titulo':p.get('titulo'),'veredito':p.get('veredito')}); continue
        agenda[k]={'item':p,'turno':turno,'status':'pendente',
                   'slot':p.get('slot_horario'),'topico':p.get('topico'),
                   'agendado_em':time.strftime('%Y-%m-%dT%H:%M:%S')}
        novos+=1
    json.dump(agenda,open(AGENDA,'w'),ensure_ascii=False,indent=1)
    print(json.dumps({'novos':novos,'pulados_veredito':pulados,'total_agenda':len(agenda)},ensure_ascii=False))

if __name__=='__main__':
    main()
