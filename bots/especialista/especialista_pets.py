#!/usr/bin/env python3
"""ESPECIALISTA DE PETS (topico 17, horario 06:30 BRT, acionado por wake via workflow_dispatch, nao por cron).
Busca por CATEGORIA/produto do topico (palavras abaixo), SEM marca em nenhuma etapa. Grava bots/especialista/candidatos_topico_pets.json.
Uso: python3 bots/especialista/especialista_pets.py [--segundos S]"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import comum_topico as C

CFG = {"thread": 17, "slot": "06:30", "kw": ["racao para cachorro", "racao para gato", "areia sanitaria", "coleira", "cama pet", "brinquedo para cachorro", "arranhador", "petisco para cachorro", "comedouro", "caixa de transporte pet"]}

if __name__ == "__main__":
    C.rodar("pets", CFG)
