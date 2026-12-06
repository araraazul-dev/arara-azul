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
        if k in ix and ix[k].get('status','aprovada')=='aprovada' and os.path.exists(os.path.join(D,ix[k]['arquivo'])): return os.path.join(D,ix[k]['arquivo'])
    return None
def salvar(link,titulo,arquivo,msg_id=None,aprovada_por=None,status='pendente'):
    ix=_ler();nome=re.sub(r'\W+','_',_n(titulo))[:50]+'.jpg'
    shutil.copy(arquivo,os.path.join(D,'img',nome))
    for k in chaves(link,titulo): ix[k]={'arquivo':'img/'+nome,'titulo':titulo,'msg_id':msg_id,'aprovada_por':aprovada_por,'status':status}
    json.dump(ix,open(IDX,'w'),ensure_ascii=False,indent=1)
def revisar_contra_banco(link,titulo,arquivo):
    """Revisora: se há imagem aprovada para o produto, a nova só vale se for idêntica; senão devolve a do banco."""
    b=buscar(link,titulo)
    if not b: return 'novo',None
    return 'usar_banco',b

def aprovar(chave_ou_titulo,por='maite'):
    """So a Maite aprova (via pai). Marca todas as chaves do mesmo arquivo como aprovadas."""
    ix=_ler();k=chave_ou_titulo if chave_ou_titulo in ix else 't:'+_n(chave_ou_titulo)
    arq=ix[k]['arquivo']
    for v in ix.values():
        if v['arquivo']==arq: v['status']='aprovada';v['aprovada_por']=por
    json.dump(ix,open(IDX,'w'),ensure_ascii=False,indent=1)
def pendentes():
    return sorted({v['arquivo'] for v in _ler().values() if v.get('status')=='pendente'})


def _gravar(ix):
    json.dump(ix,open(IDX,'w'),ensure_ascii=False,indent=1)
def reprovar(arquivo,motivo='reprovada pela Maitê',por='maite'):
    """Reprova pelo arquivo (img/xxx.jpg). Nunca volta a ser servida por buscar(); a imagem deve ser refeita."""
    ix=_ler()
    for v in ix.values():
        if v['arquivo']==arquivo: v['status']='reprovada';v['aprovada_por']=None;v['motivo']=motivo;v['revisada_por']=por
    _gravar(ix)
def aprovar_arquivo(arquivo,por='maite'):
    ix=_ler()
    for v in ix.values():
        if v['arquivo']==arquivo: v['status']='aprovada';v['aprovada_por']=por;v.pop('motivo',None)
    _gravar(ix)
def nao_aprovadas():
    """{arquivo: entrada} do que ainda NÃO está aprovado (pendente ou reprovada). É só isso que a Maitê vê."""
    r={}
    for v in _ler().values():
        if v.get('status','aprovada')!='aprovada': r[v['arquivo']]=v
    return r
# Única foto anterior a hoje que NÃO entra aprovada (decisão da Maitê): creme roxo da Elseve.
BLOQUEADAS_ANTERIORES=('elseve',)
def importar_anteriores(itens):
    """itens: lista de dicts {link,titulo,arquivo,msg_id}. Fotos de antes de hoje entram APROVADAS (aprovada_por='anterior_a_hoje'),
    exceto o creme roxo da Elseve, que entra pendente para a Maitê ver. Fotos de hoje nunca passam por aqui."""
    ix=_ler()
    for it in itens:
        t=_n(it['titulo']); bloq=any(b in t for b in BLOQUEADAS_ANTERIORES)
        salvar(it.get('link',''),it['titulo'],it['arquivo'],it.get('msg_id'),
               aprovada_por=None if bloq else 'anterior_a_hoje',status='pendente' if bloq else 'aprovada')
