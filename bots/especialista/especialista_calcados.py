#!/usr/bin/env python3
"""ESPECIALISTA DE CALCADOS (topico 13, horario 11:30 BRT, acionado por wake via workflow_dispatch, nao por cron).
Busca por CATEGORIA/produto do topico (palavras abaixo), SEM marca em nenhuma etapa. Grava bots/especialista/candidatos_topico_calcados.json.
Uso: python3 bots/especialista/especialista_calcados.py [--segundos S]"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import comum_topico as C

CFG = {"thread": 13, "slot": "11:30", "kw": ["tenis masculino", "tenis feminino", "sandalia feminina", "chinelo", "bota feminina", "sapatenis", "rasteirinha", "tenis infantil", "sapato social masculino", "papete"]}

if __name__ == "__main__":
    C.rodar("calcados", CFG)
