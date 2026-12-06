#!/usr/bin/env python3
"""ESPECIALISTA DE ESPORTES (topico 30, horario 08:00 BRT, acionado por wake via workflow_dispatch, nao por cron).
Busca por CATEGORIA/produto do topico (palavras abaixo), SEM marca em nenhuma etapa. Grava bots/especialista/candidatos_topico_esportes.json.
Uso: python3 bots/especialista/especialista_esportes.py [--segundos S]"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import comum_topico as C

CFG = {"thread": 30, "slot": "08:00", "kw": ["tenis de corrida", "bola de futebol", "halter", "corda de pular", "tapete de yoga", "luva de academia", "garrafa de agua esportiva", "bicicleta ergometrica", "camisa de time", "elastico de treino"]}

if __name__ == "__main__":
    C.rodar("esportes", CFG)
