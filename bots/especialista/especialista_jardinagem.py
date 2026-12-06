#!/usr/bin/env python3
"""ESPECIALISTA DE JARDINAGEM (topico 35, horario 10:00 BRT, acionado por wake via workflow_dispatch, nao por cron).
Busca por CATEGORIA/produto do topico (palavras abaixo), SEM marca em nenhuma etapa. Grava bots/especialista/candidatos_topico_jardinagem.json.
Uso: python3 bots/especialista/especialista_jardinagem.py [--segundos S]"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import comum_topico as C

CFG = {"thread": 35, "slot": "10:00", "kw": ["vaso para plantas", "mangueira de jardim", "regador", "terra adubada", "tesoura de poda", "kit de jardinagem", "semente", "suporte para vasos", "pulverizador"]}

if __name__ == "__main__":
    C.rodar("jardinagem", CFG)
