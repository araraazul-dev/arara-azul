#!/usr/bin/env python3
"""ESPECIALISTA (comparador) de GROW (topico 36: cultivo, estufas, iluminacao, ventilacao, vasos, substratos, fertilizantes): referencias de data/tabela.json e historico de posts x Shopee.
So lista no adm (prefixo [especialista grow], bot @nspntdnichebot); usa SEMPRE a ULTIMA tabela semanal de cada loja.
Referencia de preco = a MAIOR entre as lojas e o maior "de" do historico (data/posted.json). Marca identificavel obrigatoria
(docs/especialistas_regras_por_categoria.md: rejeita item sem marca). Faixas de desconto: data/config_regras.json (67666117).
Roda 07:30 BRT (workflow especialista_grow.yml). Nunca trava: erro vai pro adm e o resto segue.
Uso: python3 bots/especialista/especialista_grow.py [--marcas N] [--segundos S] [--sem-envio]
Saida: bots/especialista/candidatos_grow.json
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
SAIDA = Path(__file__).resolve().parent / "candidatos_grow.json"
TABELA = ROOT / "data/tabela.json"
POSTED = ROOT / "data/posted.json"
MARCAS_EXTRA = ROOT / "data/marcas_grow.json"   # lista opcional de marcas de grow (["sicflux", ...])
EXTREMA_PCT = 50.0
KW = ("vaso", "substrato", "fertilizante", "adubo", "humus", "perlita", "vermiculita", "fibra de coco", "turfa", "exaustor", "estufa", "tenda",
      "grow", "painel led", "lampada de cultivo", "refletor", "reator", "filtro de carvao", "duto", "umidificador", "desumidificador",
      "higrometro", "termohigrometro", "medidor de ph", "medidor de ec", "ph ", "npk", "bomba aeradora", "timer", "temporizador",
      "pulverizador", "tesoura de poda", "trichoderma", "bacillus", "silicato", "biochar", "diatomacea", "mamona", "farinha de osso")
MARCAS = {"sicflux", "zion farm", "terra aquatica", "advanced nutrients", "athena", "canna", "plagron", "biobizz", "mills", "vitaplan", "forth",
          "nutriplant", "mosaic", "yara", "heringer", "biomix", "bioterra", "vitaplan",
          "hortidica", "isla", "topseed"}

def e_grow(nome):
    n = " " + E.norm(nome) + " "
    return any(k in n for k in KW)

def marca_de(nome):
    n = " " + E.norm(nome) + " "
    try:
        extra = set(json.loads(MARCAS_EXTRA.read_text(encoding="utf-8")))
    except Exception:
        extra = set()
    for m in sorted(MARCAS | {E.norm(x).strip() for x in extra}, key=len, reverse=True):
        if " %s " % m in n: return m
    return None

def carregar():
    """Refs de grow: data/tabela.json (preco atual encontrado) + posts de grow de data/posted.json (maior 'de'). Marca identificavel obrigatoria."""
    refs, datas = [], {}
    if TABELA.exists():
        d = json.loads(TABELA.read_text(encoding="utf-8"))
        datas["tabela"] = (d.get("atualizado_em") or "?")[:10]
        for x in d.get("tabela", []):
            nome = (x.get("produto") or "").strip()
            m = (x.get("marca") or "").strip() or marca_de(nome)
            if x.get("preco") and nome and m and e_grow(nome):
                refs.append(("tabela", nome, m, float(x["preco"]), None))
    else:
        print("tabela.json ausente", file=sys.stderr)
    if POSTED.exists():
        for x in json.loads(POSTED.read_text(encoding="utf-8")):
            nome = (x.get("titulo") or x.get("texto_original") or "").strip().split("\n")[0]
            if x.get("topico_sugerido") == "grow" or e_grow(nome):
                m = marca_de(x.get("texto_original") or nome)
                de = x.get("preco_de")
                if m and de and e_grow(x.get("texto_original") or nome):
                    refs.append(("historico", nome, m, float(de), x.get("link_original")))
        datas["historico"] = "posted.json"
    return refs, datas

def referencia_mais_alta(refs):
    """Mesmo produto (casamento conservador) em varias fontes fica com o MAIOR preco de referencia."""
    por_marca = {}
    for r in refs: por_marca.setdefault(E.norm(r[2]).strip(), []).append(r)
    saida = {}
    for m, lst in por_marca.items():
        if not m: continue
        out = []
        for loja, nome, marca, preco, link in lst:
            alvo = None
            for o in out:
                if E.casa(o["nome"], marca, nome) and E.casa(nome, marca, o["nome"]):
                    alvo = o; break
            if alvo is None:
                out.append({"loja": loja, "nome": nome, "marca": marca, "preco": preco, "link": link, "fontes": {loja: preco}})
            else:
                alvo["fontes"][loja] = max(preco, alvo["fontes"].get(loja, 0))
                if preco > alvo["preco"]: alvo.update(loja=loja, preco=preco, link=link or alvo["link"])
        saida[m] = out
    return saida

def avisar(msg):
    tok = (os.environ.get("TELEGRAM_BOT_TOKEN") or "").strip()
    if not tok: print("ERRO (sem token):", msg, file=sys.stderr); return
    h = datetime.now(ZoneInfo("America/Sao_Paulo")).strftime("%H:%M")
    subprocess.run(["curl", "-s", "-o", "/dev/null", "-X", "POST", "https://api.telegram.org/bot%s/sendMessage" % tok,
        "--data-urlencode", "chat_id=%s" % E.ADM, "--data-urlencode", "disable_notification=true",
        "--data-urlencode", "text=\u26a0\ufe0f Especialista grow: %s (%s BRT)" % (msg, h)])

def main():
    maxm = int(sys.argv[sys.argv.index("--marcas") + 1]) if "--marcas" in sys.argv else 300
    limite = time.time() + int(sys.argv[sys.argv.index("--segundos") + 1]) if "--segundos" in sys.argv else None
    app, sec = os.environ.get("SHOPEE_APP_ID", "").strip(), os.environ.get("SHOPEE_SECRET", "").strip()
    if not app or not sec: avisar("faltam os secrets da Shopee"); sys.exit(2)
    refs, datas = carregar()
    if not refs: avisar("nenhuma referencia de grow com marca identificavel (tabela.json/posted.json); adicione marcas em data/marcas_grow.json"); sys.exit(0)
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
        defasada = [l for l, dt in datas.items() if l == "tabela" and not _recente(dt)]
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
    cab = "<b>lista grow</b>: %d candidatos (%d extremas), %d marcas.%s" % (len(ordem), sum(c["extrema"] for c in ordem), nmarcas, aviso)
    blocos, atual = [], cab
    for i, c in enumerate(ordem[:60], 1):
        refs = " / ".join("%s r$%.2f" % (l, p) for l, p in c["fontes_ref"].items())
        linha = "\n%d.%s %s\nshopee r$%.2f (%s) | ref %s (usada r$%.2f)\n%s" % (i, " EXTREMA" if c["extrema"] else "", html.escape(c["produto"]),
            c["shopee_preco"], html.escape(str(c.get("shopee_loja") or "")), refs, c["preco_ref"], c.get("link_afiliado") or "")
        if len(atual) + len(linha) > 3800: blocos.append(atual); atual = ""
        atual += linha
    blocos.append(atual)
    for b in blocos: E.enviar(b, "grow"); time.sleep(1)

if __name__ == "__main__":
    main()
