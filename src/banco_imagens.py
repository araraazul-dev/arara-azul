#!/usr/bin/env python3
"""Banco de imagens: produto -> file_id do Telegram (regra dela, 05/12).

A mesma creatina entra em promocao varias vezes no mes; quando um recorte
sai correto, ele entra no banco e os proximos posts reutilizam o file_id,
sem refazer a imagem e sem TeraBox/login. O file_id do Telegram e
permanente enquanto a mensagem existir no grupo.

Persiste em data/banco_imagens.json, commitado pelo workflow.
"""
import json
import os
import re
import unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BANCO_PATH = os.path.join(ROOT, "data", "banco_imagens.json")


def chave(nome):
    norm = unicodedata.normalize("NFKD", (nome or "").lower())
    norm = "".join(c for c in norm if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", " ", norm).strip()[:80]


def carregar():
    try:
        with open(BANCO_PATH, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def buscar(nome):
    return carregar().get(chave(nome))


def registrar(nome, file_id):
    banco = carregar()
    banco[chave(nome)] = file_id
    os.makedirs(os.path.dirname(BANCO_PATH), exist_ok=True)
    with open(BANCO_PATH, "w", encoding="utf-8") as f:
        json.dump(banco, f, ensure_ascii=False, indent=1, sort_keys=True)
