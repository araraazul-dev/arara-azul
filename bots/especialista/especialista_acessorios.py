#!/usr/bin/env python3
"""ESPECIALISTA DE ACESSORIOS (topico 29, horario 11:30 BRT, acionado por wake via workflow_dispatch, nao por cron).
Busca por CATEGORIA/produto do topico (palavras abaixo), SEM marca em nenhuma etapa. Grava bots/especialista/candidatos_topico_acessorios.json.
Uso: python3 bots/especialista/especialista_acessorios.py [--segundos S]"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import comum_topico as C

CFG = {"thread": 29, "slot": "11:30", "kw": ["relogio feminino", "relogio masculino", "bolsa feminina", "mochila", "oculos de sol", "carteira", "colar feminino", "brinco", "pulseira", "cinto"]}

if __name__ == "__main__":
    C.rodar("acessorios", CFG)
