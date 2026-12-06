#!/usr/bin/env python3
"""ESPECIALISTA DE MODA (topico 16, horario 11:30 BRT, acionado por wake via workflow_dispatch, nao por cron).
Busca por CATEGORIA/produto do topico (palavras abaixo), SEM marca em nenhuma etapa. Grava bots/especialista/candidatos_topico_moda.json.
Uso: python3 bots/especialista/especialista_moda.py [--segundos S]"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import comum_topico as C

CFG = {"thread": 16, "slot": "11:30", "kw": ["vestido feminino", "calca jeans feminina", "camiseta masculina", "conjunto feminino", "moletom", "jaqueta", "blusa feminina", "legging", "pijama", "bermuda masculina", "biquini"]}

if __name__ == "__main__":
    C.rodar("moda", CFG)
