import csv
from pathlib import Path
import tempfile
import unittest

from fiscal import ler_catalogo, processar


class TestFiscal(unittest.TestCase):
    def test_fluxo_revisado_e_reimportacao(self):
        origem = Path(__file__).parent / "exemplos/fiscal-ficticio.csv"
        linhas = ler_catalogo(origem)
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            revisao = base / "decisoes.csv"
            with revisao.open("w", newline="") as out:
                writer = csv.writer(out)
                writer.writerow(("identificador", "classe", "justificativa"))
                writer.writerow((linhas[1].identificador, "LAB-03", "=comentário"))
            resultado = base / "resultado.csv"
            self.assertEqual(processar(origem, resultado, revisao),
                             {"sugerido": 1, "revisado": 1, "validado": 1, "pendente": 1, "revisar": 1})
            self.assertIn("'=comentário", resultado.read_text())
            modificado = base / "novo.csv"
            modificado.write_text(origem.read_text().replace("Caixa", "Outra caixa"))
            with self.assertRaisesRegex(ValueError, "versão diferente"):
                processar(modificado, base / "invalido.csv", revisao)
            self.assertFalse((base / "invalido.csv").exists())
