#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Revisor de TOPICO: diz em que topico o produto fica, pela taxonomia dela (taxonomia.json).
Uso: revisor_topico.py 'titulo' TOPICO_ATUAL  -> OK / ERRADO (esperado X) / SEM-MATCH"""
import json, os, re, sys, unicodedata
IDS = {"Mercado":10,"Calçados":13,"Domésticos":14,"Farmácia":15,"Moda":16,"Pets":17,"Camping":18,"Carros":19,"Eletrônicos":20,"Viagens":21,"Unhas":22,"Makes":23,"Cosméticos":24,"Esotéricos":25,"Hobbies":26,"Serviços":27,"Livros":28,"Acessórios":29,"Esportes":30,"Jardinagem":35,"Grow":36,"Bazar":131}
def n(s): return unicodedata.normalize("NFD", s.lower()).encode("ascii", "ignore").decode()
def carregar(p=None):
    p = p or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "taxonomia.json")
    T = json.load(open(p)); idx = []
    for t, subs in T.items():
        for s, items in subs.items():
            for it in items: idx.append((n(it), t, s))
    return idx
def duplicados(idx=None):
    """Itens que constam em mais de um topico da taxonomia (ex.: Mercado x Farmácia).
    Ela ainda nao definiu qual vale; ate la = ambiguo, olho humano, sem mover nada."""
    idx = idx or carregar(); m = {}
    for it, t, s in idx: m.setdefault(it, set()).add(t)
    # escopo da pergunta feita a ela: duplicados entre Mercado e Farmácia (20 itens)
    return {it for it, ts in m.items() if "Mercado" in ts and "Farmácia" in ts}
STOP = {"de", "da", "do", "das", "dos", "para", "pra", "com", "em", "e", "p"}
def _palavras(s): return [w for w in re.findall(r"[a-z0-9]+", n(s)) if w not in STOP]
def _stem(w):
    for suf, rep in (("oes", "ao"), ("aes", "ao"), ("eis", "el"), ("ais", "al")):
        if w.endswith(suf) and len(w) > len(suf) + 2: return w[:-3] + rep
    if w.endswith("es") and len(w) > 4: return w[:-2]
    if w.endswith("s") and len(w) > 3: return w[:-1]
    return w
def _casa(a, b):
    if a == b or _stem(a) == _stem(b): return True
    curta, longa = sorted((a, b), key=len)
    return len(curta) >= 3 and len(longa) >= 4 and longa.startswith(curta)
# 67266683: itens de Pets/Camping/Viagens sao ESPECIFICOS daquele topico; so casam se o titulo tiver o contexto
CTX = {"Pets": ("pet", "pets", "cachorro", "cachorros", "cao", "caes", "gato", "gatos", "gatinho", "felino", "felinos", "canino", "caninos", "passaro", "passaros", "ave", "aves", "peixe", "peixes", "aquario", "coelho", "hamster", "roedor", "roedores", "calopsita", "dog", "cat"),
"Camping": ("camping", "acampamento", "acampar", "trilha", "barraca", "barracas"),
"Viagens": ("viagem", "viagens", "viajar", "mala", "malas", "bagagem", "bagagens", "aeroporto", "aviao")}
# itens cujo proprio nome ja e especifico do topico (casam mesmo sem palavra de contexto no titulo)
SELF_CTX = {"Pets": ("racao", "coleira", "petisco", "arranhador", "aquario", "adestr", "tapete higienico", "caixa de transporte", "antipulgas", "brinquedo"),
"Camping": ("barraca", "fogareiro", "saco de dormir", "sacos de dormir", "colchonete", "cantil", "isotermica"),
"Viagens": ("passaporte", "bagagem", "necessaire de viagem")}
def _contexto(t, wt, wi=()):
    if any(any(_casa(c, x) for x in wt) for c in CTX.get(t, ())): return True
    return any(any(_casa(c, x) for x in wi) for c in SELF_CTX.get(t, ()))
def classificar(titulo, idx=None):
    idx = idx or carregar(); wt = _palavras(titulo); achados = {}
    for it, t, s in idx:
        w = _palavras(it)
        if t in CTX and not _contexto(t, wt, w): continue
        if w and all(any(_casa(wi, x) for x in wt) for wi in w): achados.setdefault(t, []).append((len(it), s, it))
    if not achados: return None, {}
    esp = [t for t in achados if t in CTX]
    melhor = esp[0] if esp else max(achados, key=lambda t: max(x[0] for x in achados[t]))
    return melhor, achados
# Regra dela: a lista FECHADA so vale para shampoo, condicionador e mascara (capilar):
# marca na lista = MERCADO (10), fora da lista = FARMACIA (15).
# Leave-in, creme de pentear e OUTROS produtos dessas marcas = FARMACIA (15) sempre.
SCM = ("shampoo", "condicionador")  # mascara tem resolucao propria; "mascara facial" cai fora
OUTROS_CABELO = ("leave-in", "leave in", "creme de pentear", "creme para pentear")
def _dados():
    p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "marcas_mercado_cabelo.json")
    d = json.load(open(p))
    return [n(x) for x in d["mercado"]], [n(x) for x in d.get("farmacia_exemplos", [])]
def _r(esperado, topico_id, motivo):
    return ("OK (%s %d)" % (motivo, topico_id)) if esperado == topico_id else ("ERRADO: esperado %d (%s), esta em %d" % (esperado, motivo, topico_id))
def revisar(titulo, topico_id):
    t = n(titulo)
    lista, fora = _dados()
    wt = _palavras(titulo)
    # 67266683: titulo com contexto de pet/camping/viagem decide pelo topico especifico, antes das regras de cabelo
    if any(any(_casa(c, x) for x in wt) for tp in CTX for c in CTX[tp]):
        return revisar_taxonomia(titulo, topico_id)
    if any(c in t for c in OUTROS_CABELO):
        # 67258255: leave-in/creme de pentear DESSAS marcas = farmacia. Sem marca da lista: taxonomia (mercado, 67263821).
        if any(m in t for m in lista):
            return _r(15, topico_id, "leave-in/creme de pentear de marca da lista: farmacia")
        return revisar_taxonomia(titulo, topico_id)
    if "mascara" in t and "mascara facial" not in t:
        # mascara capilar: marca da lista = mercado (67246288); marca de farmacia conhecida = farmacia; sem marca = taxonomia (mercado, 67263821)
        if any(m in t for m in lista): return _r(10, topico_id, "mascara capilar de marca da lista: mercado")
        if any(m in t for m in fora): return _r(15, topico_id, "mascara capilar de marca fora da lista: farmacia")
        return revisar_taxonomia(titulo, topico_id)
    if any(c in t for c in SCM):
        esperado = 10 if any(m in t for m in lista) else 15
        return _r(esperado, topico_id, "cabelo: lista fechada" if esperado == 10 else "cabelo: fora da lista")
    return revisar_taxonomia(titulo, topico_id)
GEN = {"kit", "para", "com", "novo", "original", "premium", "profissional", "pro", "max", "plus", "mini", "ml", "g", "kg", "un", "litros", "l"}
def similar(titulo):
    """Taxonomia e referencia: sem match exato, escolhe o topico mais parecido.
    1) pistas (data/taxonomia_pistas.json); 2) maior sobreposicao de palavras com os itens."""
    base = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
    wt = [w for w in _palavras(titulo) if w not in GEN and not w.isdigit()]
    tn = " " + n(titulo) + " "
    try: pistas = json.load(open(os.path.join(base, "taxonomia_pistas.json")))
    except Exception: pistas = {}
    for top, chaves in pistas.items():
        if top.startswith("_") or top not in IDS: continue
        if any(c in tn for c in chaves): return top, "pista"
    pont = {}
    for it, t, sub in carregar():
        if t in CTX and not _contexto(t, wt, _palavras(it)): continue
        for wi in _palavras(it):
            if len(wi) > 3 and any(_casa(wi, x) for x in wt): pont[t] = pont.get(t, 0) + 1
    if pont: return max(pont, key=pont.get), "sobreposicao"
    return None, ""
def _decisoes():
    p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "duplicatas_decisao.json")
    try: return json.load(open(p))["itens"]
    except Exception: return {}
_PET = ("pet", "pets", "cachorro", "cachorros", "cao", "gato", "gatos", "animal", "animais")
def decide_duplicado(titulo, achados):
    """Item que consta em mais de um topico: decide pelo TIPO/USO (decisoes dela 67588311/67588910).
    Retorna (topico, motivo) ou None. Itens sem decisao: regra geral (bicho=Pets, unha=Unhas, maquiagem=Makes,
    camping=Camping, carro=Carros); sem contexto = None (ambiguo)."""
    wt = _palavras(titulo); D = _decisoes()
    _b = lambda w: re.sub(r"(es|s|e)$", "", w) if len(w) > 4 else w.rstrip("s")
    est = lambda a, b: a == b or _b(a) == _b(b)  # sem prefixo: "capa" nao casa "capacete"
    cand = sorted(((len(it), t, it) for it, t, _s in carregar() if all(any(est(wi, x) for x in wt) for wi in _palavras(it)) and (t not in CTX or _contexto(t, wt, _palavras(it)) or n(it).strip() in D)), key=lambda x: -x[0])
    for _, _, it in cand:
        k = n(it).strip(); d = D.get(k)
        if not d: continue
        if not all(any(est(wi, x) for x in wt) for wi in _palavras(it)): continue
        for kws, top in d.get("regras", []):
            if any(any(_casa(c, x) for x in wt) for c in kws): return top, "duplicado '%s' por tipo/uso" % it
        return d["padrao"], "duplicado '%s' (padrao decidido)" % it
    tops = set(achados)
    if len(tops) > 1:
        ctx = (("Pets", _PET), ("Unhas", ("unha", "unhas")), ("Makes", ("maquiagem", "make")), ("Camping", ("camping", "acampamento")), ("Carros", ("carro", "automotivo", "automotiva", "veicular")))
        for top, kws in ctx:
            if top in tops and any(any(_casa(c, x) for x in wt) for c in kws): return top, "duplicado por contexto (regra geral)"
    return None
def revisar_taxonomia(titulo, topico_id):
    t, a = classificar(titulo)
    sim0, como0 = similar(titulo)
    if como0 == "pista" and sim0 != t:  # pista explicita vence o casamento literal (taxonomia e so referencia)
        if IDS[sim0] == topico_id: return "OK (parecido: %s %d, pista)" % (sim0, topico_id)
        return "ERRADO: categoria mais parecida e %s (%d) por pista, esta em %d" % (sim0, IDS[sim0], topico_id)
    if t and len({x for x in a}) >= 1:
        dd = decide_duplicado(titulo, a)
        if dd:
            top, mot = dd
            if IDS[top] == topico_id: return "OK (%s %d, %s)" % (top, topico_id, mot)
            return "ERRADO: esperado %s (%d) [%s], esta em %d" % (top, IDS[top], mot, topico_id)
    if not t:
        sim, como = sim0, como0
        if not sim: return "SEM-MATCH (sem categoria parecida)"
        if IDS[sim] == topico_id: return "OK (parecido: %s %d, %s)" % (sim, topico_id, como)
        return "ERRADO: categoria mais parecida e %s (%d) por %s, esta em %d" % (sim, IDS[sim], como, topico_id)
    dups = duplicados()
    melhores = [x for v in a.values() for x in v]
    if any(it in dups for _, _, it in melhores if it in " " + n(titulo) + " " or True):
        ganhador = max((x for v in a.values() for x in v), key=lambda x: x[0])
        if ganhador[2] in dups:
            return "OK-AMBIGUO (item duplicado na taxonomia: '%s'; aguardando ela definir; nao mover)" % ganhador[2]
    if IDS.get(t) == topico_id: return "OK (%s %d)" % (t, topico_id)
    outros = [IDS[x] for x in a if IDS.get(x) == topico_id]
    if outros: return "OK-AMBIGUO (cabe em %s)" % ", ".join(a)
    return "ERRADO: esperado %s (%d), esta em %d" % (t, IDS[t], topico_id)
if __name__ == "__main__": print(revisar(sys.argv[1], int(sys.argv[2])))
