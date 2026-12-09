#!/usr/bin/env python3
"""MODULO COMUM dos especialistas por topico (cada topico tem seu proprio especialista_<topico>.py e workflow proprio; aqui so o codigo de busca/filtro compartilhado).
ESPECIALISTA POR TOPICO (um por topico do grupo). Busca por CATEGORIA/produto (lista de palavras genericas em
data/especialistas_topicos.json), SEM marca em nenhuma etapa. Fonte gratis: API de afiliados da Shopee (ja devolve o link de afiliado dela).
Referencia "de" = preco listado com o desconto real da propria Shopee (priceDiscountRate); so entra item com desconto real, loja boa (Mall, nota >= 4.5)
e limiar de data/config_regras.json. Saida: bots/especialista/candidatos_topico_<topico>.json (quem posta le este arquivo).
Acionado por dispatch (wake), nao por cron. Uso: python3 bots/especialista/especialista_topico.py --topico domesticos [--segundos S]"""
import json, os, sys, time
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
sys.path.insert(0, str(Path(__file__).resolve().parent))
import especialista as E

def rodar(topico, cfg):
    limite = time.time() + int(sys.argv[sys.argv.index("--segundos") + 1]) if "--segundos" in sys.argv else time.time() + 600
    app, sec = os.environ.get("SHOPEE_APP_ID", "").strip(), os.environ.get("SHOPEE_SECRET", "").strip()
    if not app or not sec: E.avisar("faltam secrets Shopee (%s)" % topico); sys.exit(2)
    cands, erros, seg, vistos = [], 0, 0, set()
    buscas = list(cfg["kw"])
    for kw in buscas:
        if time.time() > limite: break
        try:
            nodes = []
            for pg in (1, 2):
                n = E.shopee(kw, pg, app, sec); nodes += n; seg = 0
                if len(n) < 50: break
                time.sleep(2.5)
        except Exception as e:
            erros += 1; seg += 1; print("erro busca %s: %s" % (kw, str(e)[:120]), file=sys.stderr)
            if seg >= 6: E.avisar("especialista %s: API da Shopee falhando (%s)" % (topico, str(e)[:80])); break
            time.sleep(3); continue
        st = {"n": len(nodes), "taxa": 0, "loja": 0, "lim": 0}
        for c in nodes:
            try:
                por = float(c.get("priceMin") or c["price"]); taxa = float(c.get("priceDiscountRate") or 0)
            except (ValueError, KeyError): continue
            if taxa > 0: st["taxa"] += 1
            if taxa <= 0 or taxa >= 95: continue
            if not E.boa_loja(c): continue
            st["loja"] += 1
            de = round(por / (1 - taxa / 100.0), 2)
            if not E.limiar_ok(de, por) or por < 5: continue
            st["lim"] += 1
            k = c.get("productLink") or c["productName"]
            if k in vistos: continue
            vistos.add(k)
            cands.append({"categoria": kw, "produto": c["productName"], "de": de, "por": por, "taxa": taxa, "loja": c.get("shopName"),
                          "nota": c.get("ratingStar"), "vendas": c.get("sales"), "link_produto": c.get("productLink"), "imagem": c.get("imageUrl")})
        print("busca %s: %s" % (kw, st)); time.sleep(4.0)
    # lojas monitoradas do topico (pedido dela 82323278): varre o catalogo da loja inteira
    for shopid in cfg.get("lojas", []):
        if time.time() > limite: break
        try:
            nodes = []
            for pg in range(1, 21):
                n = E.shopee_loja(shopid, pg, app, sec); nodes += n
                if len(n) < 50: break
                time.sleep(2.5)
        except Exception as e:
            erros += 1; print("erro loja %s: %s" % (shopid, str(e)[:120]), file=sys.stderr); continue
        st = {"n": len(nodes), "taxa": 0, "loja": 0, "lim": 0}
        for c in nodes:
            try:
                por = float(c.get("priceMin") or c["price"]); taxa = float(c.get("priceDiscountRate") or 0)
            except (ValueError, KeyError): continue
            if taxa > 0: st["taxa"] += 1
            if taxa <= 0 or taxa >= 95: continue
            st["loja"] += 1
            de = round(por / (1 - taxa / 100.0), 2)
            if not E.limiar_ok(de, por) or por < 5: continue
            st["lim"] += 1
            k = c.get("productLink") or c["productName"]
            if k in vistos: continue
            vistos.add(k)
            cands.append({"categoria": "loja:%s" % (c.get("shopName") or shopid), "produto": c["productName"], "de": de, "por": por, "taxa": taxa, "loja": c.get("shopName"),
                          "nota": c.get("ratingStar"), "vendas": c.get("sales"), "link_produto": c.get("productLink"), "imagem": c.get("imageUrl")})
        print("loja %s: %s" % (shopid, st)); time.sleep(4.0)
    cands.sort(key=lambda x: -(x["de"] - x["por"]) * min(1, float(x.get("vendas") or 0) / 50.0 + 0.2))
    hoje = datetime.now(ZoneInfo("America/Sao_Paulo")).strftime("%Y-%m-%d %H:%M")
    # lista grande: divide entre os 3 turnos (manha 06-12h, tarde 12-18h, noite 18-24h BRT), melhores espalhados
    for i, c in enumerate(cands[:40]): c["turno"] = ("manha", "tarde", "noite")[i % 3]
    out = E.ROOT / "bots/especialista" / ("candidatos_topico_%s.json" % topico)
    out.write_text(json.dumps({"gerado": hoje, "topico": topico, "thread": cfg["thread"], "erros": erros, "candidatos": cands[:40]}, ensure_ascii=False, indent=1), encoding="utf-8")
    print("topico %s: %d buscas, %d candidatos, %d erros" % (topico, len(cfg["kw"]), len(cands), erros))
    if cands: print("amostra:", json.dumps(cands[0], ensure_ascii=False)[:400])

