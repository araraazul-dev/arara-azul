#!/usr/bin/env python3
"""ESPECIALISTA DE UNHAS (topico 22, horario 11:30 BRT, acionado por wake via workflow_dispatch, nao por cron).
Busca por CATEGORIA/produto do topico (palavras abaixo), SEM marca em nenhuma etapa. Grava bots/especialista/candidatos_topico_unhas.json.
Uso: python3 bots/especialista/especialista_unhas.py [--segundos S]"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import comum_topico as C

CFG = {"thread": 22, "slot": "11:30", "kw": ["esmalte", "gel para unhas", "alicate de cuticula", "lixa de unha", "cabine de unha", "kit de unhas", "unhas postica"]}

if __name__ == "__main__":
    C.rodar("unhas", CFG)
