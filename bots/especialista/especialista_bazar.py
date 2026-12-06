#!/usr/bin/env python3
"""ESPECIALISTA (comparador) de BAZAR (topico 131: cozinha, mesa, cama/mesa/banho, organizacao, limpeza domestica, decoracao, utilidades): tabela Zaffari (categorias de bazar) e Panvel (itens de bazar) x Shopee.
So lista no adm (prefixo [especialista bazar], bot @nspntdnichebot); usa SEMPRE a ULTIMA tabela semanal de cada loja.
Referencia de preco = a MAIOR entre as lojas e o maior "de" do historico (data/posted.json). Marca identificavel obrigatoria
(docs/especialistas_regras_por_categoria.md: rejeita item sem marca). Faixas de desconto: data/config_regras.json (67666117).
Roda 07:30 BRT (workflow especialista_bazar.yml). Nunca trava: erro vai pro adm e o resto segue.
Uso: python3 bots/especialista/especialista_bazar.py [--marcas N] [--segundos S] [--sem-envio]
Saida: bots/especialista/candidatos_bazar.json
"""

import json, os, sys, time, html, subprocess
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parent))
import especialista as E
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / "src"))
try:
    import cronico as CR
except Exception:
    CR = None

ROOT = E.ROOT
SAIDA = Path(__file__).resolve().parent / "candidatos_bazar.json"
PANVEL = ROOT / "bots/panvel/data/tabela_panvel.json"
ZAF = ROOT / "bots/zaffari/tabela_zaffari.json"
EXTREMA_PCT = 50.0
CATS = {"utensilios de cozinha", "artigos de festas", "caixas termicas", "praia e piscina", "banho", "cama", "decoracao", "mesa",
        "pratos e aparelhos de jantar", "copos e tacas", "faqueiros e talheres", "panelas", "acessorios de cozinha", "organizacao",
        "itens de limpeza", "acessorios para churrasco", "vassouras", "acessorio de limpeza", "panos", "esponjas e la", "conservacao de sapatos"}
KW = ("garrafa termica", "squeeze", "pote ", "potes", "marmita", "lancheira", "panela", "frigideira", "copo ", "caneca", "jarra", "organizador", "cesto", "balde")

def e_bazar(nome, cat=None):
    if cat is not None and E.norm(cat).strip() in CATS: return True
    n = " " + E.norm(nome) + " "
    return cat is None and any(k in n for k in KW)

def carregar():
    refs, datas = [], {}
    if ZAF.exists():
        d = json.loads(ZAF.read_text(encoding="utf-8"))
        datas["zaffari"] = str(d.get("data") or "?")
        for x in d.get("linhas") or []:
            p = x.get("preco_cheio") or x.get("preco_atual")
            if p and x.get("produto") and x.get("marca") and e_bazar(x["produto"], x.get("categoria") or ""):
                refs.append(("zaffari", x["produto"].strip(), x["marca"], float(p), x.get("link")))
    else:
        print("tabela zaffari ausente", file=sys.stderr)
    if PANVEL.exists():
        d = json.loads(PANVEL.read_text(encoding="utf-8"))
        datas["panvel"] = (d.get("atualizado_em") or "?")[:10]
        for x in d.get("tabela", []):
            if x.get("preco") and x.get("produto") and x.get("marca") and E.norm(x["marca"]).strip() != "panvel" and e_bazar(x["produto"]):
                refs.append(("panvel", x["produto"].strip(), x["marca"], float(x["preco"]), x.get("link")))
    else:
        print("tabela panvel ausente", file=sys.stderr)
    return refs, datas

def referencia_mais_alta(refs):
    """Une Sephora e Panvel: o mesmo produto (casamento conservador) fica com o MAIOR preco de referencia."""
    por_marca = {}
    for r in refs: por_marca.setdefault(E.norm(r[2]).strip(), []).append(r)
    saida = {}
    for m, lst in por_marca.items():
        if not m: continue
        out = []
        for loja, nome, marca, preco, link in lst:
            alvo = None
            for o in out:
                if o["loja"] != loja and E.casa(o["nome"], marca, nome) and E.casa(nome, marca, o["nome"]):
                    alvo = o; break
            if alvo is None:
                out.append({"loja": loja, "nome": nome, "marca": marca, "preco": preco, "link": link, "fontes": {loja: preco}})
            else:
                alvo["fontes"][loja] = preco
                if preco > alvo["preco"]: alvo.update(loja=loja, preco=preco, link=link)
        saida[m] = out
    return saida

def avisar(msg):
    tok = (os.environ.get("TELEGRAM_BOT_TOKEN") or "").strip()
    if not tok: print("ERRO (sem token):", msg, file=sys.stderr); return
    h = datetime.now(ZoneInfo("America/Sao_Paulo")).strftime("%H:%M")
    subprocess.run(["curl", "-s", "-o", "/dev/null", "-X", "POST", "https://api.telegram.org/bot%s/sendMessage" % tok,
        "--data-urlencode", "chat_id=%s" % E.ADM, "--data-urlencode", "disable_notification=true",
        "--data-urlencode", "text=\u26a0\ufe0f Especialista bazar: %s (%s BRT)" % (msg, h)])

def main():
    maxm = int(sys.argv[sys.argv.index("--marcas") + 1]) if "--marcas" in sys.argv else 300
    limite = time.time() + int(sys.argv[sys.argv.index("--segundos") + 1]) if "--segundos" in sys.argv else None
    app, sec = os.environ.get("SHOPEE_APP_ID", "").strip(), os.environ.get("SHOPEE_SECRET", "").strip()
    if not app or not sec: avisar("faltam os secrets da Shopee"); sys.exit(2)
    refs, datas = carregar()
    if not refs: avisar("nenhuma tabela encontrada no repo"); sys.exit(2)
    por_marca = referencia_mais_alta(refs)
    marcas = sorted((m for m in por_marca if m and m != "panvel"), key=lambda m: -len(por_marca[m]))[:maxm]
    hoje = datetime.now(ZoneInfo("America/Sao_Paulo")).strftime("%Y-%m-%d")
    cands, erros, consultas, seguidos = [], 0, 0, 0
    from concurrent.futures import ThreadPoolExecutor, as_completed
    def consultar(m):
        if limite and time.time() > limite: return m, None, "tempo"
        ach, n = [], 0
        try:
            for pg in (1, 2):
                nodes = E.shopee(m, pg, app, sec); n += 1; ach += nodes
                if len(nodes) < 50: break
                time.sleep(0.4)
            time.sleep(0.4)
            return m, ach, n
        except Exception as e:
            return m, None, str(e)[:120]
    resultados = {}
    with ThreadPoolExecutor(max_workers=5) as ex:
        futs = [ex.submit(consultar, m) for m in marcas]
        for f in as_completed(futs):
            m, ach, info = f.result()
            if ach is None:
                if info == "tempo": continue
                erros += 1; seguidos += 1; print("erro marca %s: %s" % (m, info), file=sys.stderr)
                if seguidos >= 12: avisar("API da Shopee falhando (%d erros seguidos): %s" % (erros, info[:100])); os._exit(3)
            else:
                seguidos = 0; consultas += info; resultados[m] = ach
    print("marcas consultadas: %d de %d" % (len(resultados), len(marcas)))
    for m in marcas:
        if m not in resultados: continue
        achados = resultados[m]
        for ref in por_marca[m]:
            melhor = None
            if CR:  # historico: maior "de" ja visto em posts do mesmo produto (data/posted.json)
                try:
                    h = CR.historico(ref["nome"])
                    if h and h > ref["preco"]:
                        ref["fontes"]["historico"] = h; ref["preco"] = h
                except Exception:
                    pass
            for c in achados:
                try: cp = float(c.get("priceMin") or c["price"])
                except (ValueError, KeyError): continue
                if not E.casa(ref["nome"], ref["marca"], c["productName"]) or not E.boa_loja(c) or not E.limiar_ok(ref["preco"], cp): continue
                if melhor is None or cp < melhor[0]: melhor = (cp, c)
            if melhor:
                cp, c = melhor
                pct = round((ref["preco"] - cp) / ref["preco"] * 100, 1)
                cands.append({"produto": ref["nome"], "marca": ref["marca"], "preco_ref": ref["preco"], "fontes_ref": ref["fontes"],
                              "link_ref": ref["link"], "shopee_nome": c["productName"], "shopee_preco": cp, "desconto_pct": pct,
                              "extrema": pct >= EXTREMA_PCT, "shopee_loja": c.get("shopName"), "shopee_nota": c.get("ratingStar"),
                              "link_afiliado": c.get("offerLink"), "imagem": c.get("imageUrl")})
    SAIDA.write_text(json.dumps({"data": hoje, "tabelas": datas, "consultas": consultas, "candidatos": cands}, ensure_ascii=False, indent=1), encoding="utf-8")
    print("marcas: %d, consultas: %d, candidatos: %d (extremas: %d), tabelas: %s" % (len(marcas), consultas, len(cands), sum(c["extrema"] for c in cands), datas))
    if "--sem-envio" not in sys.argv:
        defasada = [l for l, dt in datas.items() if l in ("panvel", "zaffari") and not _recente(dt)]
        aviso = (" Tabela defasada: " + ", ".join("%s de %s" % (l, datas[l]) for l in defasada) + ".") if defasada else ""
        enviar_lista(cands, len(marcas), aviso)

def _recente(dt):
    # tabelas sao semanais: so avisa se tiver mais de 8 dias
    from datetime import timedelta
    for f in ("%d/%m/%Y", "%Y-%m-%d"):
        try: return datetime.now() - datetime.strptime(dt[:10], f) <= timedelta(days=8)
        except Exception: pass
    return False

def enviar_lista(cands, nmarcas, aviso):
    ordem = sorted(cands, key=lambda c: (not c["extrema"], -(c["preco_ref"] - c["shopee_preco"])))
    cab = "<b>lista bazar</b>: %d candidatos (%d extremas), %d marcas.%s" % (len(ordem), sum(c["extrema"] for c in ordem), nmarcas, aviso)
    blocos, atual = [], cab
    for i, c in enumerate(ordem[:60], 1):
        refs = " / ".join("%s r$%.2f" % (l, p) for l, p in c["fontes_ref"].items())
        linha = "\n%d.%s %s\nshopee r$%.2f (%s) | ref %s (usada r$%.2f)\n%s" % (i, " EXTREMA" if c["extrema"] else "", html.escape(c["produto"]),
            c["shopee_preco"], html.escape(str(c.get("shopee_loja") or "")), refs, c["preco_ref"], c.get("link_afiliado") or "")
        if len(atual) + len(linha) > 3800: blocos.append(atual); atual = ""
        atual += linha
    blocos.append(atual)
    for b in blocos: E.enviar(b, "bazar"); time.sleep(1)

if __name__ == "__main__":
    main()
