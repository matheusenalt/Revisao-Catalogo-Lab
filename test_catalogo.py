import csv
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from catalogo import processar


class TestCatalogo(unittest.TestCase):
    def test_fila_e_colisoes(self):
        with TemporaryDirectory() as d:
            target = Path(d) / "fila.csv"
            original = Path("exemplos/catalogo.csv")
            self.assertEqual(processar(original, target), 3)
            with target.open() as file:
                rows = list(csv.DictReader(file))
            self.assertEqual([r["estado"] for r in rows], ["validado", "revisar", "revisar"])
            self.assertIn("repetido", rows[2]["motivo"])
            with self.assertRaises(FileExistsError):
                processar(original, target)

    def test_entrada_malformada_nao_publica_fila(self):
        with TemporaryDirectory() as d:
            source, target = Path(d) / "in.csv", Path(d) / "out.csv"
            source.write_text("item,categoria,preco\nLAB-001,livro\n")
            with self.assertRaises(ValueError):
                processar(source, target)
            self.assertFalse(target.exists())
