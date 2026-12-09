#!/usr/bin/env python3
"""ESPECIALISTA (comparador) de FARMACIA/BELEZA: compara as tabelas Panvel e Sephora com a Shopee.

Regras dela: tabelas lidas do repo (ultima versao + data; se a do dia falhou, a anterior e a data aparece);
casamento conservador (marca + nome-base + gramatura/quantidade + variacao, qualquer duvida descarta);
limiar por faixa de preco em data/config_regras.json (67666117); 100% gratis; erro vai pro adm pelo
@curadoriapromosonsabot. Fonte de preco automatica e gratis hoje: API de afiliados da Shopee (busca por
palavra-chave, ja devolve o link de afiliado dela). ML/Amazon/Magalu bloqueiam datacenter (sondado 06/12).

Uso: python3 bots/especialista/especialista.py [--loja panvel|sephora] [--marcas N] [--sem-envio]
Saida: bots/especialista/candidatos_farmacia.json (+ resumo no adm).
"""
import json, os, re, sys, time, hashlib, unicodedata, subprocess
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent.parent
SAIDA = Path(__file__).resolve().parent / "candidatos_farmacia.json"
ADM = "-5387656596"
CFG = json.loads((ROOT / "data" / "config_regras.json").read_text(encoding="utf-8"))["especialistas"]
TABELAS = {"panvel": ROOT / "bots/panvel/data/tabela_panvel.json", "sephora": ROOT / "bots/sephora/data/tabela_sephora.json"}
STOP = {"de", "da", "do", "das", "dos", "com", "para", "e", "em", "a", "o", "c", "kit", "un", "und", "unidades", "unidade", "original", "oficial", "novo", "frete", "gratis"}
UNID = re.compile(r"(\d+(?:\.\d+)?)\s*(kg|g|mg|ml|l|lt|unidades|unidade|und|un)\b")

def norm(s):
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9., ]", " ", s))

def chave_busca(nome):
    """Sem marca (ordem dela): agrupa/busca pelas 3 primeiras palavras do produto."""
    return " ".join(norm(nome).split()[:3])

def gram(s):
    """Todas as medidas do nome, normalizadas (g, ml, un). Conjunto."""
    out = set()
    for v, u in UNID.findall(norm(s).replace(",", ".")):
        v = float(v)
        if u == "kg": v, u = v * 1000, "g"
        elif u in ("l", "lt"): v, u = v * 1000, "ml"
        elif u in ("unidades", "unidade", "und"): u = "un"
        out.add((round(v, 1), u))
    return out

def palavras(s):
    s = UNID.sub(" ", norm(s).replace(",", "."))
    return [t for t in re.findall(r"[a-z0-9]+", s) if t not in STOP]

def numeros(s):  # tons/versoes (cor 10, fps 95, no 5): precisam ser iguais nos dois lados
    return {t for t in palavras(s) if t.isdigit()}

def limiar_ok(ref, cand):
    """Faixas dela (67666117): ate R$10 = desconto > R$1,50; depois % por faixa do preco de referencia."""
    d = ref - cand
    for f in CFG["faixas"]:
        if f["ate"] is None or ref <= f["ate"]:
            return d > f["desconto_reais_maior_que"] if "desconto_reais_maior_que" in f else d >= ref * f["pct"] / 100.0
    return False

def casa(ref_nome, ref_marca, cand_nome):
    """Casamento conservador. Retorna True so se for claramente o MESMO produto."""
    n = norm(cand_nome)
    marca = norm(ref_marca).strip()
    if marca and marca not in n: return False
    gr, gc = gram(ref_nome), gram(cand_nome)
    if not gr or not gr <= gc: return False            # mesma gramatura/quantidade, obrigatoria
    pr, pc = palavras(ref_nome), set(palavras(cand_nome))
    base = [t for t in pr if t not in set(palavras(marca))]
    if len(base) < 1 or not all(t in pc for t in base): return False
    if numeros(ref_nome) != numeros(cand_nome) and not numeros(ref_nome) <= numeros(cand_nome): return False
    if numeros(cand_nome) - numeros(ref_nome) - {str(int(v)) for v, _ in gc if v == int(v)}: return False  # outra cor/tom/versao
    return True

def shopee(keyword, pagina=1, app=None, sec=None):
    import urllib.request
    q = ('{productOfferV2(keyword:%s,limit:50,page:%d,sortType:2){nodes{productName price priceMin priceMax priceDiscountRate shopName shopType ratingStar sales productLink imageUrl}}}'
         % (json.dumps(keyword), pagina))
    p = json.dumps({"query": q}, separators=(",", ":")); ts = str(int(time.time()))
    sig = hashlib.sha256((app + ts + p + sec).encode()).hexdigest()
    req = urllib.request.Request("https://open-api.affiliate.shopee.com.br/graphql", p.encode(),
        {"Content-Type": "application/json", "Authorization": "SHA256 Credential=%s, Timestamp=%s, Signature=%s" % (app, ts, sig)})
    for t in range(4):
        try:
            d = json.load(urllib.request.urlopen(req, timeout=25))
            if d.get("errors"): raise RuntimeError(str(d["errors"])[:200])
            return d["data"]["productOfferV2"]["nodes"]
        except Exception as e:
            if t == 3: raise
            time.sleep(5 * (t + 1))

def shopee_loja(shopid, pagina=1, app=None, sec=None):
    """Itens de UMA loja monitorada (pedido dela 82323278: especialista acompanha lojas)."""
    import urllib.request
    q = ('{productOfferV2(shopId:%d,limit:50,page:%d){nodes{productName price priceMin priceMax priceDiscountRate shopName shopType ratingStar sales productLink imageUrl}}}'
         % (int(shopid), pagina))
    p = json.dumps({"query": q}, separators=(",", ":")); ts = str(int(time.time()))
    sig = hashlib.sha256((app + ts + p + sec).encode()).hexdigest()
    req = urllib.request.Request("https://open-api.affiliate.shopee.com.br/graphql", p.encode(),
        {"Content-Type": "application/json", "Authorization": "SHA256 Credential=%s, Timestamp=%s, Signature=%s" % (app, ts, sig)})
    for t in range(4):
        try:
            d = json.load(urllib.request.urlopen(req, timeout=25))
            if d.get("errors"): raise RuntimeError(str(d["errors"])[:200])
            return d["data"]["productOfferV2"]["nodes"]
        except Exception as e:
            if t == 3: raise
            time.sleep(5 * (t + 1))

def oficial(c):
    st = c.get("shopType") or []
    return 1 in st or 2 in st  # 1 = Shopee Mall (loja oficial), 2 = Preferido(nao basta sozinho; exige nota abaixo)

def boa_loja(c):
    try: nota = float(c.get("ratingStar") or 0)
    except ValueError: nota = 0
    return (1 in (c.get("shopType") or [])) and nota >= 4.5

def avisar(msg):
    tok = (os.environ.get("TELEGRAM_BOT_TOKEN") or "").strip()
    if not tok: print("ERRO (sem token):", msg, file=sys.stderr); return
    h = datetime.now(ZoneInfo("America/Sao_Paulo")).strftime("%H:%M")
    subprocess.run(["curl", "-s", "-o", "/dev/null", "-X", "POST", "https://api.telegram.org/bot%s/sendMessage" % tok,
        "--data-urlencode", "chat_id=%s" % ADM, "--data-urlencode", "disable_notification=true",
        "--data-urlencode", "text=\u26a0\ufe0f Especialista farmacia: %s (%s BRT)" % (msg, h)])

def enviar(txt, nome="farmacia"):
    txt = "<b>[especialista %s]</b>\n%s" % (nome, txt)
    tok = (os.environ.get("TELEGRAM_BOT_TOKEN") or "").strip()
    if not tok: return
    subprocess.run(["curl", "-s", "-o", "/dev/null", "-X", "POST", "https://api.telegram.org/bot%s/sendMessage" % tok,
        "--data-urlencode", "chat_id=%s" % ADM, "--data-urlencode", "disable_notification=true", "--data-urlencode", "parse_mode=HTML",
        "--data-urlencode", "text=" + txt])

def main():
    lojas = [sys.argv[sys.argv.index("--loja") + 1]] if "--loja" in sys.argv else list(TABELAS)
    maxm = int(sys.argv[sys.argv.index("--marcas") + 1]) if "--marcas" in sys.argv else 400
    app, sec = os.environ.get("SHOPEE_APP_ID", "").strip(), os.environ.get("SHOPEE_SECRET", "").strip()
    if not app or not sec: avisar("faltam os secrets da Shopee"); sys.exit(2)
    itens, datas = [], {}
    for loja in lojas:
        p = TABELAS[loja]
        if not p.exists(): print("tabela %s ausente" % loja, file=sys.stderr); continue
        d = json.loads(p.read_text(encoding="utf-8"))
        datas[loja] = (d.get("atualizado_em") or d.get("data") or "?")[:10]
        for x in d.get("tabela") or d.get("linhas") or []:
            _p = x.get("preco") or x.get("preco_cheio")
            if _p and x.get("produto"): itens.append((loja, x["produto"].strip(), "", float(_p), x.get("link")))
    if not itens: avisar("nenhuma tabela Panvel/Sephora encontrada no repo"); sys.exit(2)
    hoje = datetime.now(ZoneInfo("America/Sao_Paulo")).strftime("%Y-%m-%d")
    por_marca = {}
    for it in itens: por_marca.setdefault(chave_busca(it[1]), []).append(it)
    marcas = sorted((m for m in por_marca if m and m != "panvel"), key=lambda m: -len(por_marca[m]))[:maxm]
    cands, erros, consultas, seguidos = [], 0, 0, 0
    limite = time.time() + int(sys.argv[sys.argv.index("--segundos") + 1]) if "--segundos" in sys.argv else None
    for m in marcas:
        if limite and time.time() > limite: print("tempo esgotado, parando nas marcas ja feitas"); break
        achados = []
        try:
            for pg in (1, 2):
                nodes = shopee(m, pg, app, sec); consultas += 1; achados += nodes; seguidos = 0
                if len(nodes) < 50: break
                time.sleep(0.4)
        except Exception as e:
            erros += 1; seguidos += 1; print("erro marca %s: %s" % (m, str(e)[:120]), file=sys.stderr)
            if seguidos >= 8: avisar("API da Shopee falhando (%d erros seguidos): %s" % (erros, str(e)[:100])); sys.exit(3)
            continue
        for loja, nome, marca, preco, link in por_marca[m]:
            melhor = None
            for c in achados:
                try: cp = float(c.get("priceMin") or c["price"])
                except (ValueError, KeyError): continue
                if not casa(nome, marca, c["productName"]) or not boa_loja(c) or not limiar_ok(preco, cp): continue
                if melhor is None or cp < melhor[0]: melhor = (cp, c)
            if melhor:
                cp, c = melhor
                cands.append({"loja_ref": loja, "produto": nome, "marca": marca, "preco_ref": preco, "link_ref": link,
                              "shopee_nome": c["productName"], "shopee_preco": cp, "shopee_loja": c.get("shopName"),
                              "shopee_nota": c.get("ratingStar"), "link_produto": c.get("productLink"), "imagem": c.get("imageUrl")})
        time.sleep(0.4)
    SAIDA.write_text(json.dumps({"data": hoje, "tabelas": datas, "consultas": consultas, "candidatos": cands}, ensure_ascii=False, indent=1), encoding="utf-8")
    print("marcas consultadas: %d, consultas: %d, candidatos: %d, tabelas: %s" % (len(marcas), consultas, len(cands), datas))
    if "--sem-envio" not in sys.argv:
        defasada = [l for l, dt in datas.items() if dt != hoje]
        aviso = (" Tabela defasada: " + ", ".join("%s de %s" % (l, datas[l]) for l in defasada) + ".") if defasada else ""
        enviar_lista(cands, len(marcas), aviso)

def desconto(c):
    return c["preco_ref"] - c["shopee_preco"]

def enviar_lista(cands, nmarcas, aviso):
    """Lista do topico farmacia no adm (nao posta no grupo): maiores descontos em R$ primeiro."""
    import html
    ordem = sorted(cands, key=desconto, reverse=True)
    cab = "<b>lista farmácia</b> (slot 06:00): %d candidatos, %d buscas.%s" % (len(ordem), nmarcas, aviso)
    blocos, atual = [], cab
    for i, c in enumerate(ordem[:60], 1):
        linha = "\n%d. %s\nshopee r$%.2f (%s) | %s r$%.2f\n%s" % (i, html.escape(c["produto"]), c["shopee_preco"],
            html.escape(str(c.get("shopee_loja") or "")), c["loja_ref"], c["preco_ref"], c.get("link_produto") or "")
        if len(atual) + len(linha) > 3800: blocos.append(atual); atual = ""
        atual += linha
    blocos.append(atual)
    for b in blocos: enviar(b); time.sleep(1)

if __name__ == "__main__":
    main()
