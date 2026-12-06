"""Banco de imagens aprovadas. Índice por produto (ASIN/ML id/titulo normalizado).
Uso: buscar(link, titulo) -> caminho da imagem aprovada ou None; salvar(link, titulo, arquivo, msg_id)
Regra: se o produto já tem imagem aprovada, REUSAR; só refazer se a revisora reprovar."""
import json,os,re,shutil,unicodedata
D=os.path.join(os.path.dirname(__file__),'..','data','banco_imagens')
IDX=os.path.join(D,'index.json')
def _n(t):
    t=unicodedata.normalize('NFKD',t.lower()).encode('ascii','ignore').decode()
    return re.sub(r'[^a-z0-9]+',' ',t.replace('☆',' ')).strip()
def chaves(link='',titulo=''):
    k=[]
    for m in re.finditer(r'(MLBU?\d{6,}|B0[A-Z0-9]{8}|meli\.la/[\w-]+)',link or ''): k.append(m.group(1).lower() if m.group(1).startswith('meli') else m.group(1))
    if titulo: k.append('t:'+_n(titulo))
    return k
def _ler():
    return json.load(open(IDX)) if os.path.exists(IDX) else {}
def buscar(link='',titulo=''):
    ix=_ler()
    for k in chaves(link,titulo):
        if k in ix and os.path.exists(os.path.join(D,ix[k]['arquivo'])): return os.path.join(D,ix[k]['arquivo'])
    return None
def salvar(link,titulo,arquivo,msg_id=None,aprovada_por='ponte'):
    ix=_ler();nome=re.sub(r'\W+','_',_n(titulo))[:50]+'.jpg'
    shutil.copy(arquivo,os.path.join(D,'img',nome))
    for k in chaves(link,titulo): ix[k]={'arquivo':'img/'+nome,'titulo':titulo,'msg_id':msg_id,'aprovada_por':aprovada_por}
    json.dump(ix,open(IDX,'w'),ensure_ascii=False,indent=1)
def revisar_contra_banco(link,titulo,arquivo):
    """Revisora: se há imagem aprovada para o produto, a nova só vale se for idêntica; senão devolve a do banco."""
    b=buscar(link,titulo)
    if not b: return 'novo',None
    return 'usar_banco',b
