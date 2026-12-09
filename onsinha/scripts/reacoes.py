#!/usr/bin/env python3
"""Reacoes automaticas do grupo "promocoes da onsinha" (-1005612336690).

Roda no passo que posta/edita o item (tg.py), onde preco e "de" ja estao na legenda.
Regras lidas de data/config_regras.json ("reacoes.regras"), fonte 67904981 (06/12):
  - preco 10 < p <= 50: desconto > 30%  -> ❤️‍🔥
  - preco > 50: desconto > 50%          -> ❤️‍🔥
  - desconto > 70% (qualquer preco)     -> 🔥 na hora
  - abaixo de R$10: sem ❤️‍🔥
  - 🔥 do MAIOR desconto absoluto em R$ do periodo (manha ate 12h, tarde ate 18h,
    noite ate 23:59), um por periodo: `python3 reacoes.py maior [manha|tarde|noite]`
    (sem argumento, usa o periodo que acabou de fechar).
Estado: /downloads/state/reacoes_estado.json (itens do dia + 🔥 de periodo ja dados).
"""
import json, os, re, subprocess, sys, time, html
from datetime import datetime
from zoneinfo import ZoneInfo

CHAT = os.environ.get('TG_CHAT') or '-1005612336690'
TZ = ZoneInfo('America/Sao_Paulo')
STATE = '/downloads/state/reacoes_estado.json'
CFG = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'data', 'config_regras.json')
PERIODOS = {'manha': (0, 12), 'tarde': (12, 18), 'noite': (18, 24)}
FOGO, CORACAO = '🔥', '❤️‍🔥'

def _token():
    return open('/home/sandbox/.vault/onsinhabot-36aeba/password').read().strip()

def _api(m, data):
    c = ['curl', '-s', '-m', '30', '-X', 'POST', f'https://api.telegram.org/bot{_token()}/{m}']
    for k, v in data.items():
        c += ['--form-string', f'{k}={v}']
    try:
        return json.loads(subprocess.run(c, capture_output=True, text=True).stdout)
    except Exception:
        return {'ok': False, 'description': 'sem resposta'}

def _num(s):
    return float(s.replace('.', '').replace(',', '.'))

def parse(caption):
    """(preco, preco_de) da legenda no padrao: <s>de: r$X</s> <a>r$Y ...</a>. None se faltar."""
    t = html.unescape(re.sub(r'<[^>]+>', '', caption or '')).lower()
    de = re.search(r'de:\s*r\$\s*([\d.]+(?:,\d+)?)', t)
    por = re.search(r'(?<![\w:])r\$\s*([\d.]+(?:,\d+)?)', t[de.end():]) if de else None
    if not (de and por):
        return None
    return _num(por.group(1)), _num(de.group(1))

def regras():
    try:
        return json.load(open(CFG))['reacoes']['regras']
    except Exception:
        return [{'emoji': CORACAO, 'preco_min_exclusivo': 10, 'preco_max': 50, 'desconto_maior_que_pct': 30},
                {'emoji': CORACAO, 'preco_maior_que': 50, 'desconto_maior_que_pct': 50},
                {'emoji': FOGO, 'desconto_maior_que_pct': 70}]

def emojis_para(preco, de):
    if not preco or not de or de <= preco:
        return []
    pct = (de - preco) / de * 100
    out = []
    for r in regras():
        if pct <= r['desconto_maior_que_pct']:
            continue
        if 'preco_min_exclusivo' in r and not preco > r['preco_min_exclusivo']:
            continue
        if 'preco_max' in r and not preco <= r['preco_max']:
            continue
        if 'preco_maior_que' in r and not preco > r['preco_maior_que']:
            continue
        if r['emoji'] not in out:
            out.append(r['emoji'])
    return out

def _estado():
    try:
        st = json.load(open(STATE))
    except Exception:
        st = {}
    st.setdefault('itens', {}); st.setdefault('periodo_fogo', {})
    return st

def _salva(st):
    os.makedirs(os.path.dirname(STATE), exist_ok=True)
    json.dump(st, open(STATE, 'w'), ensure_ascii=False)

def reagir(message_id, emojis):
    """Define as reacoes do bot na mensagem. Se o par falhar, tenta um por um (prioridade 🔥)."""
    if not emojis:
        return []
    def tenta(lst):
        r = _api('setMessageReaction', {'chat_id': CHAT, 'message_id': str(message_id),
                 'reaction': json.dumps([{'type': 'emoji', 'emoji': e} for e in lst], ensure_ascii=False)})
        return r.get('ok')
    if tenta(emojis):
        return emojis
    for e in sorted(emojis, key=lambda x: x != FOGO)[:1]:
        if tenta([e]):
            return [e]
    return []

def ao_postar(message_id, caption):
    """Chamado por tg.py apos send/sendid/media/edit OK. Nunca levanta erro."""
    try:
        p = parse(caption)
        if not p or not message_id:
            return []
        preco, de = p
        st = _estado()
        agora = datetime.now(TZ)
        st['itens'][str(message_id)] = {'ts': agora.isoformat(), 'dia': agora.strftime('%Y-%m-%d'),
                                        'preco': preco, 'de': de, 'desc_rs': round(de - preco, 2)}
        # limpa dias antigos
        hoje = agora.strftime('%Y-%m-%d')
        st['itens'] = {k: v for k, v in st['itens'].items() if v['dia'] >= hoje or k == str(message_id)}
        ems = emojis_para(preco, de)
        # preserva o 🔥 de periodo ja dado a esta mensagem
        if str(message_id) in st['periodo_fogo'].values() and FOGO not in ems:
            ems.append(FOGO)
        feito = reagir(message_id, ems)
        _salva(st)
        return feito
    except Exception as e:
        print('reacoes: erro', e)
        return []

def periodo_atual(agora):
    for nome, (a, b) in PERIODOS.items():
        if a <= agora.hour < b:
            return nome

def maior_do_periodo(nome=None):
    agora = datetime.now(TZ)
    if not nome:  # periodo que acabou de fechar (12h->manha, 18h->tarde, 23:59->noite)
        h = agora.hour
        nome = 'manha' if 11 <= h < 15 else 'tarde' if 17 <= h < 21 else 'noite'
    a, b = PERIODOS[nome]
    dia = agora.strftime('%Y-%m-%d')
    chave = f'{dia}:{nome}'
    st = _estado()
    if chave in st['periodo_fogo']:
        print('ja deu', chave, st['periodo_fogo'][chave]); return
    cand = [(v['desc_rs'], k) for k, v in st['itens'].items()
            if v['dia'] == dia and a <= datetime.fromisoformat(v['ts']).hour < b]
    if not cand:
        print('sem itens no periodo', chave); return
    rs, mid = max(cand)
    ok = reagir(int(mid), sorted(set(emojis_para(st['itens'][mid]['preco'], st['itens'][mid]['de']) + [FOGO])))
    if ok:
        st['periodo_fogo'][chave] = mid; _salva(st)
    print('🔥 periodo', chave, 'msg', mid, f'R$ {rs}', 'ok' if ok else 'falhou')

if __name__ == '__main__':
    if sys.argv[1:2] == ['maior']:
        maior_do_periodo(sys.argv[2] if len(sys.argv) > 2 else None)
    elif sys.argv[1:2] == ['teste']:
        print(parse(sys.argv[2]), emojis_para(*(parse(sys.argv[2]) or (0, 0))))
