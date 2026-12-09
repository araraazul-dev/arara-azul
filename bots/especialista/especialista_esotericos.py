#!/usr/bin/env python3
"""ESPECIALISTA DE ESOTERICOS (topico 25, horario 11:30 BRT, acionado por wake via workflow_dispatch, nao por cron).
Busca por CATEGORIA/produto do topico (palavras abaixo), SEM marca em nenhuma etapa. Grava bots/especialista/candidatos_topico_esotericos.json.
Uso: python3 bots/especialista/especialista_esotericos.py [--segundos S]"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import comum_topico as C

CFG = {"thread": 25, "slot": "11:30", "kw": ["caixa de incenso", "incenso massala", "palo santo", "salvia branca", "selenita", "cristal de quartzo", "pedra natural", "kit cristais", "baralho de tarot", "vela aromatica", "difusor de aromas", "oraculo", "sal grosso"]}

if __name__ == "__main__":
    C.rodar("esotericos", CFG)
