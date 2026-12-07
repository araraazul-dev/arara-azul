#!/usr/bin/env python3
"""AVISOS: sorteia, 1x por dia, o horario (BRT) de cada leitura dos grupos de WhatsApp de promocao
nas janelas 5-6h (noite), 11-12h (manha) e 17-18h (tarde). Grava em data/avisos.json.
O agente e acordado nesses horarios (e de 15 em 15 min para gerar imagens da proxima categoria)."""
import json, random, os
from datetime import datetime
from zoneinfo import ZoneInfo
J = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'avisos.json')
JAN = {'noite': 5, 'manha': 11, 'tarde': 17}
hoje = datetime.now(ZoneInfo('America/Sao_Paulo')).strftime('%Y-%m-%d')
try: d = json.load(open(J))
except Exception: d = {}
if d.get('dia') != hoje:
    d = {'dia': hoje, 'leituras_whatsapp': {k: f'{h:02d}:{random.randint(0, 59):02d}' for k, h in JAN.items()},
         'gerar_imagens_a_cada_min': 15}
    json.dump(d, open(J, 'w'), ensure_ascii=False, indent=1)
print(json.dumps(d, ensure_ascii=False))
