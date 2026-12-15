# Revisão de catálogo | laboratório

Importação de CSV, validação, classificação de pendências e exportação para revisão humana. Os registros e as regras são fictícios. Cada linha recebe um estado e os motivos da revisão. O programa preserva a entrada e exige um caminho de saída novo.

```sh
python3 catalogo.py exemplos/catalogo.csv fila.csv
python3 -m unittest -v
```

O exemplo aceita categorias `livro` e `papelaria` e preços decimais positivos. A fila CSV é uma demonstração técnica e não deve ser usada para decisões tributárias nem como aconselhamento fiscal.
