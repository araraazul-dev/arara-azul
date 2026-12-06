#!/usr/bin/env python3
"""ESPECIALISTA DE ELETRONICOS (topico 20, horario 07:30 BRT, acionado por wake via workflow_dispatch, nao por cron).
Busca por CATEGORIA/produto do topico (palavras abaixo), SEM marca em nenhuma etapa. Grava bots/especialista/candidatos_topico_eletronicos.json.
Uso: python3 bots/especialista/especialista_eletronicos.py [--segundos S]"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import comum_topico as C

CFG = {"thread": 20, "slot": "07:30", "kw": ["fone de ouvido bluetooth", "caixa de som bluetooth", "smartwatch", "carregador portatil", "cabo usb c", "mouse sem fio", "teclado sem fio", "webcam", "ssd", "roteador wifi", "camera de seguranca", "lampada inteligente"]}

if __name__ == "__main__":
    C.rodar("eletronicos", CFG)
