#!/usr/bin/env python3
"""ESPECIALISTA DE HOBBIES (topico 26, horario 10:30 BRT, acionado por wake via workflow_dispatch, nao por cron).
Busca por CATEGORIA/produto do topico (palavras abaixo), SEM marca em nenhuma etapa. Grava bots/especialista/candidatos_topico_hobbies.json.
Uso: python3 bots/especialista/especialista_hobbies.py [--segundos S]"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import comum_topico as C

CFG = {"thread": 26, "slot": "10:30", "kw": ["quebra cabeca", "kit de pintura", "massinha de modelar", "jogo de tabuleiro", "caneta brush", "kit de croche", "lego", "violao", "bastidor de bordado", "caderno de desenho"],
       "lojas": [284860571]}  # 284860571 = kinkong.br "Simple Game" (jogos; pedido dela 82323278)

if __name__ == "__main__":
    C.rodar("hobbies", CFG)
