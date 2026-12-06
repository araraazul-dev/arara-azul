import re,sys
MK=('mercado livre','shopee','amazon','nike','shein')
LINK=re.compile(r'^https://(onelink\.shein\.com/63/\w+\?(?:shc|ismg_ol)=[\w-]+|meli\.la/[\w-]+|s\.shopee\.com\.br/[\w-]+|link\.amazon/[\w-]+|www\.amazon\.com\.br/dp/[A-Z0-9]{10}\?tag=maitww065-20|www\.awin1\.com/cread\.php\?awinmid=17652&awinaffid=3175004&ued=\S+)$')
def lint(html):
    """Retorna lista de erros; vazia = ok. Padrão: linha1 <a>☆ título</a>; [linha2 <s>..</s> <a>r$..</a>] ; última <a>marketplace 🐆</a>"""
    e=[]
    L=[l for l in html.strip().split('\n') if l.strip()]
    if len(L)<3:e.append('precisa de 3 linhas (título / preço / marketplace 🐆)')
    hrefs=re.findall(r'href="([^"]+)"',html)
    for h in hrefs:
        if not LINK.match(h):e.append(f'link não é de afiliada dela: {h}')
    if len(set(hrefs))>1:e.append('links diferentes no mesmo post')
    if not L:return e+['vazio']
    m=re.fullmatch(r'<a href="[^"]+">☆ ([^<]+)</a>',L[0])
    if not m:e.append('linha 1 deve ser <a href=LINK>☆ título</a>')
    elif m.group(1)!=m.group(1).lower():e.append('título deve ser minúsculo')
    if re.search(r'<a [^>]*>(?:(?!</a>).)*<s>',html) or re.search(r'<s>(?:(?!</s>).)*<a ',html):e.append('preço antigo não pode ter link (regra 3)')
    m2=re.fullmatch(r'(?:<b>)?<s>de: r\$([\d.,]+)</s>(?:</b>)? <a href="[^"]+">r\$([\d.,]+)([^<]*)</a>',L[1]) if len(L)>=2 else None
    if not m2:e.append('linha 2 deve ser: [<b>]<s>de: r$X</s>[</b>] <a>r$Y (nota)</a> (antigo tachado, "de: r$", sem link)')
    else:
        de=float(m2.group(1).replace('.','').replace(',','.'));por=float(m2.group(2).replace('.','').replace(',','.'))
        neg=L[1].startswith('<b><s>')
        if de>1.3*por and por>10 and not neg:e.append('faltou NEGRITO no de: r$ (antes >30% acima e preço > r$10)')
        if not(de>1.3*por and por>10) and neg:e.append('negrito indevido no de: r$')
    if re.search(r'\(-?\d+%\)',re.sub(r'<[^>]+>','',html)):e.append('sem percentual no padrão novo')
    last=L[-1]
    if not re.fullmatch(r'<a href="[^"]+">(%s)( 🐆)?</a>'%'|'.join(MK),last):e.append('última linha deve ser <a>marketplace</a> em minúsculo')
    plain=re.sub(r'<[^>]+>','',html)
    for mm in re.finditer(r'\(([^)]*)\)',plain):
        if any(k in mm.group(1).lower() for k in MK+('magalu','cobasi','zaffari','panvel','sephora','amazon')):e.append(f'loja entre parênteses: ({mm.group(1)})')
    if m and re.search(r'\bprotetor\b',m.group(1)) and not re.search(r'protetor (solar|labial|térmico|capilar|de ouvido)',m.group(1)):e.append('protetor solar: título deve dizer "protetor solar"')
    if re.search(r'selo|preço na foto',plain,re.I):e.append('texto de selo')
    return e
def check(html):
    e=lint(html)
    import re as _r
    _t=_r.search(r'☆ ([^<]+)<',html)
    _low=html.lower()
    for _w in ('o boticário','boticario','beleza na web'):
        if _w in _low: e.append('produto vetado (boticário/beleza na web (perfume liberado por ela 5/dez)): '+_w)
    if _t and len('☆ '+_t.group(1).strip())>30 and not __import__('os').environ.get('ALLOW_LONG'): e.append('título maior que 30 caracteres com ☆ (precisa caber em 1 linha; ALLOW_LONG=1 só p/ título ditado por ela)')
    if _t:
        _tt=_t.group(1).lower()
        if re.search(r'\b\d+[.,]?\d*\s?(kg|g|mg|ml|l|un|cm)\b',_tt) and 'ração' not in _tt and 'racao' not in _tt: e.append('título sem peso/volume/medida (só ração leva peso) - regra 69805558/69808013')
        if re.search(r'\b\d+\s?w\b',_tt) and not re.search(r'air ?fryer|secador|chapinha|ventilador|batedeira|omeleteira|liquidificador|aspirador|ferro|cafeteira|torradeira|sanduicheira|fritadeira|purificador|grill|processador|mixer|microondas|forno|lavadora|prancha|escova|modelador|aquecedor|panela elétrica|panela eletrica',_tt): e.append('potência só em eletro')
    if _t:
        for _w in ('gourmet','castrado','castrados'):
            if _w in _t.group(1).lower(): e.append('título não pode ter "%s" (ordem dela)'%_w)
    if e:
        print('BLOQUEADO (padrão):');[print(' -',x) for x in e];sys.exit(3)
if __name__=='__main__':
    e=lint(sys.argv[1]);print('OK' if not e else 'FALHA: '+'; '.join(e))
