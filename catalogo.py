"""Classifica registros sintéticos e exporta uma fila de revisão humana."""
import argparse
import csv
from decimal import Decimal, InvalidOperation
from pathlib import Path
import re

FIELDS = ("item", "categoria", "preco")
RESULT = ("linha", *FIELDS, "estado", "motivo")
CATEGORIES = {"livro", "papelaria"}


def revisar(registro):
    reasons = []
    item = registro["item"].strip()
    category = registro["categoria"].strip().lower()
    if not re.fullmatch(r"LAB-[0-9]{3}", item):
        reasons.append("identificador de exemplo inválido")
    if category not in CATEGORIES:
        reasons.append("categoria fora do exemplo")
    price = registro["preco"].strip()
    try:
        if not re.fullmatch(r"[0-9]{1,7}(?:\.[0-9]{1,2})?", price) or Decimal(price) <= 0:
            reasons.append("preço inválido")
    except InvalidOperation:
        reasons.append("preço inválido")
    return reasons


def cell(value):
    # Planilhas podem executar fórmulas em campos textuais de CSV.
    return "'" + value if value.lstrip().startswith(("=", "+", "-", "@")) else value


def processar(source, target):
    if source.resolve() == target.resolve():
        raise ValueError("Entrada e saída precisam ser arquivos distintos.")
    with source.open(newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)
        if tuple(reader.fieldnames or ()) != FIELDS:
            raise ValueError("Cabeçalho esperado: item,categoria,preco.")
        rows = []
        seen = set()
        for row in reader:
            if set(row) != set(FIELDS) or any(x is None for x in row.values()):
                raise ValueError(f"Quantidade de colunas inválida na linha {reader.line_num}.")
            item = row["item"].strip()
            reasons = revisar(row)
            if item in seen:
                reasons.append("identificador repetido")
            seen.add(item)
            rows.append((reader.line_num, *map(cell, (row[k] for k in FIELDS)),
                         "revisar" if reasons else "validado", "; ".join(reasons)))
    # A fila só é criada depois de validar a estrutura de toda a entrada.
    with target.open("x", newline="", encoding="utf-8") as output:
        writer = csv.writer(output)
        writer.writerow(RESULT)
        writer.writerows(rows)
    return len(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("origem", type=Path)
    parser.add_argument("fila", type=Path)
    args = parser.parse_args()
    try:
        print(f"{processar(args.origem, args.fila)} registros revisados.")
    except (OSError, ValueError) as error:
        parser.exit(1, str(error) + "\n")
