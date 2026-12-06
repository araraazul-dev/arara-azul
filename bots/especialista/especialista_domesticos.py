#!/usr/bin/env python3
"""ESPECIALISTA DE DOMESTICOS (topico 14, horario 07:00 BRT, acionado por wake via workflow_dispatch, nao por cron).
Busca por CATEGORIA/produto do topico (palavras abaixo), SEM marca em nenhuma etapa. Grava bots/especialista/candidatos_topico_domesticos.json.
Uso: python3 bots/especialista/especialista_domesticos.py [--segundos S]"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import comum_topico as C

CFG = {"thread": 14, "slot": "07:00", "kw": ["air fryer", "liquidificador", "batedeira", "cafeteira", "panela antiaderente", "jogo de panelas", "aspirador de po", "ferro de passar", "ventilador", "sanduicheira", "secador de cabelo", "chapinha", "processador de alimentos", "garrafa termica", "organizador de cozinha"]}

if __name__ == "__main__":
    C.rodar("domesticos", CFG)
