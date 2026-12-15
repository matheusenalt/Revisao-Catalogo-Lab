"""Normaliza catálogos fictícios e registra as decisões manuais por linha."""

import argparse
from collections import Counter
import csv
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import re

from catalogo import cell

COLUNAS = ("produto", "descricao", "ncm_ficticio", "classe_ficticia")
REFERENCIA = {"99000001": {"LAB-01"}, "99000002": {"LAB-02", "LAB-03"}}
LIMITE_LINHAS = 10000


@dataclass(frozen=True)
class Linha:
    numero: int
    produto: str
    descricao: str
    ncm: str
    classe: str

    @property
    def identificador(self):
        # A revisão anterior só se aplica à mesma versão normalizada do produto.
        dados = json.dumps([self.produto, self.descricao, self.ncm, self.classe], ensure_ascii=False)
        return hashlib.sha256(dados.encode()).hexdigest()


def ler_catalogo(origem):
    with origem.open(newline="", encoding="utf-8-sig") as arquivo:
        leitor = csv.DictReader(arquivo, strict=True)
        if tuple(leitor.fieldnames or ()) != COLUNAS:
            raise ValueError("Cabeçalho de catálogo sintético inválido.")
        linhas = []
        for posicao, campos in enumerate(leitor, 1):
            if posicao > LIMITE_LINHAS or None in campos or any(v is None for v in campos.values()):
                raise ValueError(f"Estrutura inválida ou limite excedido na linha {leitor.line_num}.")
            linhas.append(Linha(
                leitor.line_num, campos["produto"].strip().upper(),
                " ".join(campos["descricao"].split()),
                campos["ncm_ficticio"].strip().replace(".", ""),
                campos["classe_ficticia"].strip().upper(),
            ))
    return linhas


def ler_revisoes(arquivo):
    if arquivo is None:
        return {}
    with arquivo.open(newline="", encoding="utf-8-sig") as entrada:
        leitor = csv.DictReader(entrada, strict=True)
        if tuple(leitor.fieldnames or ()) != ("identificador", "classe", "justificativa"):
            raise ValueError("A revisão exige identificador,classe,justificativa.")
        revisoes = {}
        for posicao, item in enumerate(leitor, 1):
            if posicao > LIMITE_LINHAS or None in item or any(v is None for v in item.values()):
                raise ValueError("Estrutura da planilha de revisões inválida.")
            token = item["identificador"].strip()
            classe = item["classe"].strip().upper()
            justificativa = item["justificativa"].strip()
            if not re.fullmatch(r"[0-9a-f]{64}", token) or not justificativa or token in revisoes:
                raise ValueError("Revisão repetida, sem justificativa ou com identificador inválido.")
            revisoes[token] = (classe, justificativa)
        return revisoes


def avaliar(linha, duplicado, revisao):
    if duplicado or not re.fullmatch(r"LAB-[0-9]{3}", linha.produto) or not linha.descricao:
        return "inconsistente", "", "Identificador, descrição ou duplicidade"
    opcoes = REFERENCIA.get(linha.ncm, set())
    if not opcoes:
        return "pendente", "", "NCM fora da referência fictícia"
    if revisao:
        classe, motivo = revisao
        if classe not in opcoes:
            raise ValueError(f"Classe manual incompatível na linha {linha.numero}.")
        return "revisado", classe, motivo
    if linha.classe in opcoes:
        return "validado", linha.classe, "Valor informado compatível"
    if not linha.classe and len(opcoes) == 1:
        return "sugerido", next(iter(opcoes)), "Única opção sintética"
    return "revisar", "", "Classe ausente, ambígua ou divergente"


def processar(origem, destino, revisoes=None):
    linhas = ler_catalogo(origem)
    decisoes = ler_revisoes(revisoes)
    contagem = Counter(linha.produto for linha in linhas)
    invalidas = decisoes.keys() - {linha.identificador for linha in linhas}
    if invalidas:
        raise ValueError("A revisão se refere a uma versão diferente do catálogo.")
    resultados = [
        (linha, avaliar(linha, contagem[linha.produto] > 1, decisoes.get(linha.identificador)))
        for linha in linhas
    ]
    with destino.open("x", encoding="utf-8", newline="") as saida:
        writer = csv.writer(saida)
        writer.writerow(("linha", *COLUNAS, "identificador", "situacao", "classe_final", "justificativa"))
        for linha, (situacao, classe, motivo) in resultados:
            writer.writerow((linha.numero, *map(cell, (linha.produto, linha.descricao, linha.ncm, linha.classe)),
                             linha.identificador, situacao, classe, cell(motivo)))
    return Counter(situacao for _, (situacao, _, _) in resultados)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalogo", type=Path)
    parser.add_argument("saida", type=Path)
    parser.add_argument("--revisoes", type=Path)
    args = parser.parse_args()
    try:
        print(dict(processar(args.catalogo, args.saida, args.revisoes)))
    except (OSError, ValueError, csv.Error) as error:
        parser.exit(1, f"{error}\n")
