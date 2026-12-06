#!/usr/bin/env python3
"""ESPECIALISTA DE LIVROS (topico 28, horario 09:00 BRT, acionado por wake via workflow_dispatch, nao por cron).
Busca por CATEGORIA/produto do topico (palavras abaixo), SEM marca em nenhuma etapa. Grava bots/especialista/candidatos_topico_livros.json.
Uso: python3 bots/especialista/especialista_livros.py [--segundos S]"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import comum_topico as C

CFG = {"thread": 28, "slot": "09:00", "kw": ["livro", "box de livros", "livro infantil", "livro de colorir", "agenda", "caderno", "livro de receitas", "manga"]}

if __name__ == "__main__":
    C.rodar("livros", CFG)
