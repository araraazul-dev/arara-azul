#!/usr/bin/env python3
# Render check dos posts recentes do grupo onsinhafavs via widget publico t.me/<grupo>/<id>?embed=1
# Uso: python3 rendercheck.py [janela]   (padrao: ultimos 20 posts vivos)
import json, re, os, sys, time, urllib.request, html as htmlmod

STATE = '/downloads/state/render_check_state.json'
CSV = '/downloads/state/v2/titulos_hoje_2026-12-04.csv'
UA = {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120.0 Safari/537.36'}
GRUPO = 'onsinhafavs'

def fetch(url):
    for _ in range(3):
        req = urllib.request.Request(url, headers=UA)
        try:
            d = urllib.request.urlopen(req, timeout=25).read().decode('utf-8', 'replace')
            if d:
                return d
        except Exception:
            pass
        time.sleep(1.2)
    return ''

def digits(s):
    return re.sub(r'\D', '', s or '')

def load_posts():
    posts, moved_targets, moved_orig = {}, {}, set()
    import csv as csvmod
    with open(CSV, encoding='utf-8') as f:
        for row in csvmod.reader(f):
            if not row or not row[0].strip().isdigit():
                continue
            pid = int(row[0]); topcell = row[1] if len(row) > 1 else ''
            title = row[2] if len(row) > 2 else ''
            price = row[4] if len(row) > 4 else ''
            de = row[5] if len(row) > 5 else ''
            if 'APAGADO' in title.upper():
                moved_orig.add(pid); continue
            m = re.match(r'(\d+)\(movido->(\d+) t(\d+)\)', topcell)
            if m:
                posts[pid] = None  # original movido = apagado
                moved_orig.add(pid)
                moved_targets[int(m.group(2))] = dict(id=int(m.group(2)), topic=int(m.group(3)),
                                                      title=title, price=price, de=de)
                continue
            mt = re.match(r'(\d+)', topcell)
            posts[pid] = dict(id=pid, topic=int(mt.group(1)) if mt else None,
                              title=title, price=price, de=de)
    try:
        extra = json.load(open('/downloads/state/render_moved.json'))
        for k, (tgt, ttopic) in extra.items():
            k = int(k)
            if k in posts and posts[k]:
                moved_targets[tgt] = dict(id=tgt, topic=ttopic, title=posts[k]['title'],
                                          price=posts[k]['price'], de=posts[k]['de'])
            moved_orig.add(k)
    except FileNotFoundError:
        pass
    posts.update(moved_targets)
    # apagados registrados
    try:
        for l in open('/downloads/state/apagados_por_mim.txt'):
            l = l.strip()
            if l.isdigit(): moved_orig.add(int(l))
    except FileNotFoundError: pass
    try:
        for l in open('/downloads/state/apagados_por_ela.jsonl'):
            l = l.strip()
            if l: moved_orig.add(json.loads(l)['id'])
    except FileNotFoundError: pass
    for d in moved_orig:
        posts.pop(d, None)
    return {k: v for k, v in posts.items() if v}

def check_post(p):
    probs, notes = [], []
    pid, topic = p['id'], p.get('topic')
    h = fetch(f'https://t.me/{GRUPO}/{pid}?embed=1')
    if not h or 'tgme_widget_message' not in h:
        probs.append(f'{pid}: NAO renderiza no widget (apagado ou erro)')
        return probs, notes, None, None
    pm = re.search(r"tgme_widget_message_photo_wrap[^>]*background-image:url\('([^']+)'\)", h)
    photo = pm.group(1) if pm else None
    if not photo:
        probs.append(f'{pid}: sem foto no widget')
    tm = re.search(r'<div class="tgme_widget_message_text js-message_text"[^>]*>(.*?)</div>', h, re.S)
    cap = tm.group(1) if tm else ''
    text = htmlmod.unescape(re.sub(r'<[^>]+>', ' ', cap))
    text = re.sub(r'\s+', ' ', text).strip()
    if not cap:
        probs.append(f'{pid}: sem caption')
    else:
        lines = [l for l in re.split(r'<br\s*/?>', cap) if l.strip()]
        if '☆' not in lines[0]:
            probs.append(f'{pid}: linha 1 sem ☆')
        links = re.findall(r'href="([^"]+)"', cap)
        if not links:
            probs.append(f'{pid}: caption sem link')
        for l in links:
            if 'meli.la' in l:
                continue
            if 'amazon.com.br' in l and 'tag=maitww065-20' in l:
                continue
            if 'link.amazon' in l:
                continue
            probs.append(f'{pid}: link fora do padrao dela: {l[:60]}')
        if 'r$' not in text and 'r&#036;' not in cap:
            probs.append(f'{pid}: sem preco r$')
        lasttxt = re.sub(r'<[^>]+>', '', lines[-1]).strip().lower() if lines else ''
        if not any(w in lasttxt for w in ('mercado livre', 'amazon', 'shopee', 'shein')):
            probs.append(f'{pid}: ultima linha nao parece marketplace ({lasttxt[:40]})')
        td = digits(text)
        def hasnum(x):
            dx = digits(x)
            if not dx:
                return True
            forms = {dx, dx.rstrip('0') or dx}
            return any(f and f in td for f in forms)
        if not hasnum(p.get('price', '').split(' ')[0]):
            probs.append(f'{pid}: preco {p["price"]} nao consta na caption')
        if not hasnum(p.get('de', '')):
            probs.append(f'{pid}: de-por {p["de"]} nao consta na caption')
    # topico NAO eh verificavel de fora: o grupo nao expoe topicos na web publica.
    # o topico sai confirmado pela resposta da API (message_thread_id) no envio.
    return probs, notes, photo, text

def main():
    window = int(sys.argv[1]) if len(sys.argv) > 1 else 20
    posts = load_posts()
    maxid = max(posts)
    sel = [posts[i] for i in sorted(posts) if i >= maxid - window + 1]
    try:
        state = json.load(open(STATE))
    except Exception:
        state = {'snap': {}, 'reported': {}}
    all_probs, notes = [], []
    for p in sel:
        probs, nt, photo, captext = check_post(p)
        key = str(p['id'])
        sig = photo or ''
        old = state['snap'].get(key)
        if old and photo and old.get('photo') != photo and not probs:
            notes.append(f'{p["id"]}: foto mudou desde o ultimo ciclo (edicao recente?)')
        if captext:
            state['snap'][key] = {'photo': photo, 'cap': captext[:300]}
        # nao repetir alerta ja reportado
        newp = [x for x in probs if state['reported'].get(key) != ';'.join(sorted(probs))]
        all_probs += newp
        if probs:
            state['reported'][key] = ';'.join(sorted(probs))
        notes += nt
        time.sleep(0.15)
    json.dump(state, open(STATE, 'w'), ensure_ascii=False, indent=1)
    print(json.dumps({'checked': [p['id'] for p in sel], 'problems': all_probs, 'notes': notes},
                     ensure_ascii=False, indent=1))

if __name__ == '__main__':
    main()
