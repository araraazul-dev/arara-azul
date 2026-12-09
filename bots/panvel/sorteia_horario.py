#!/usr/bin/env python3
"""PANVEL: sorteia 1x por dia o horario (BRT) de geracao da tabela, entre 4h00 e 4h45.
A auto-cadeia do workflow roda a cada ~10 min; o primeiro ciclo apos o horario
sorteado gera a tabela. Teto de 4h45 para a tabela sair ate ~4h55 (a leitora
do grupo entra as 5h). Grava em bots/panvel/data/horario_do_dia.json.
Uso: python3 sorteia_horario.py  -> imprime NOVO se sorteou agora, e o horario HH:MM."""
import json, random, os
from datetime import datetime
from zoneinfo import ZoneInfo

J = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'horario_do_dia.json')
hoje = datetime.now(ZoneInfo('America/Sao_Paulo')).strftime('%Y-%m-%d')
try:
    d = json.load(open(J))
except Exception:
    d = {}
if d.get('dia') != hoje:
    d = {'dia': hoje, 'horario': '04:%02d' % random.randint(0, 45)}
    json.dump(d, open(J, 'w'), ensure_ascii=False, indent=1)
    print('NOVO')
print(d['horario'])
