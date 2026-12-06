#!/usr/bin/env python3
"""ESPECIALISTA DE CARROS (topico 19, horario 11:00 BRT, acionado por wake via workflow_dispatch, nao por cron).
Busca por CATEGORIA/produto do topico (palavras abaixo), SEM marca em nenhuma etapa. Grava bots/especialista/candidatos_topico_carros.json.
Uso: python3 bots/especialista/especialista_carros.py [--segundos S]"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import comum_topico as C

CFG = {"thread": 19, "slot": "11:00", "kw": ["aspirador automotivo", "capa de banco automotivo", "suporte de celular veicular", "tapete automotivo", "compressor de ar portatil", "camera de re", "carregador veicular", "limpador automotivo", "cera automotiva", "som automotivo"]}

if __name__ == "__main__":
    C.rodar("carros", CFG)
