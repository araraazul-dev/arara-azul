#!/usr/bin/env python3
"""ESPECIALISTA DE CAMPING (topico 18, horario 11:00 BRT, acionado por wake via workflow_dispatch, nao por cron).
Busca por CATEGORIA/produto do topico (palavras abaixo), SEM marca em nenhuma etapa. Grava bots/especialista/candidatos_topico_camping.json.
Uso: python3 bots/especialista/especialista_camping.py [--segundos S]"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import comum_topico as C

CFG = {"thread": 18, "slot": "11:00", "kw": ["barraca de camping", "saco de dormir", "cadeira dobravel", "lanterna led", "mochila de trilha", "caixa termica", "fogareiro", "colchonete", "garrafa termica esportiva"]}

if __name__ == "__main__":
    C.rodar("camping", CFG)
