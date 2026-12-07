#!/usr/bin/env python3
"""ESPECIALISTA DE HOBBIES (topico 27, horario 10:30 BRT, acionado por wake via workflow_dispatch, nao por cron).
Busca por CATEGORIA/produto do topico (palavras abaixo), SEM marca em nenhuma etapa. Grava bots/especialista/candidatos_topico_servicos.json.
Uso: python3 bots/especialista/especialista_servicos.py [--segundos S]"""
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import comum_topico as C

CFG = json.load(open(str(Path(__file__).resolve().parents[2] / "data" / "especialistas_topicos.json")))["servicos"]

if __name__ == "__main__":
    C.rodar("servicos", CFG)
