# onsinha-curadoria
Automação da curadoria de promoções do grupo "promoções da onsinha" (Telegram, @onsinhafavs).

REGRA PERMANENTE (áudio da Maitê 63609185): tudo que puder ficar no GitHub dela fica lá. Todo código, script, config e automação, novo ou existente, vai pro repo dela, commitado e documentado. Nada de código só no disco/sandbox.

## Estrutura
- scripts/tg.py: envia/edita/apaga posts (token lido do cofre, nunca no código). Bloqueia foto fora do onca_ok e marca repetida.
- scripts/lint.py: padrão de legenda. scripts/brandrule.py: 1 post por marca por dia.
- scripts/cutrgba.py, cut*.py, mlcut.py: recorte de produto e fundo de onça.
- scripts/rendercheck.py, vizcheck.py, poll_posted.py: verificações a cada 5 min.
- scripts/shopee_*.py, amz*.py: links de afiliada. digest.py: resumo dos turnos.
- docs/log.md: regras e histórico. data/: listas auxiliares.
Segredos: nunca no repo (tokens via cofre).
