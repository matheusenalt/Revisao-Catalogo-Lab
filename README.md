# Revisão de Catálogo Fiscal

Laboratório de importação e revisão assistida de catálogos fiscais. Os NCM e as classes do exemplo são fictícios e servem para exercitar o processo.

<p><img src="assets/python.svg" width="23" height="23" alt="python"></p>

## Contexto e problema

Planilhas operacionais trazem formatações inconsistentes, registros repetidos e itens cuja classificação exige conferência humana.

## Objetivos

Validar o lote, destacar exceções, preservar decisões manuais e exportar uma fila rastreável.

## Participação profissional

Desenvolvi automação de conferência e revisão de catálogos e organizei o fluxo para tratar exceções com validação humana.

## Tecnologias na experiência profissional

Python e Firebird no fluxo de extração e conferência de catálogos de ERP.

## Tecnologias na demonstração

Python 3.12, CSV UTF-8, SHA-256 e unittest.

## Arquitetura conceitual

```mermaid
flowchart LR
    CSV --> Normalizacao --> RegrasSinteticas[Validação sintética]
    Revisoes[Revisões anteriores] --> RegrasSinteticas
    RegrasSinteticas --> Resultado[Resultado e fila]
    Resultado --> Revisor --> Revisoes
```

## Decisões técnicas

A impressão digital inclui os campos normalizados da linha. Uma revisão de outra versão exige nova conferência. Entradas ambíguas ficam na fila. Células iniciadas por operadores recebem proteção contra interpretação de fórmula na exportação.

## Funcionamento

O importador valida cabeçalho, normaliza NCM e classes, conta duplicidades, aplica a referência fictícia e exporta a linha de origem, a situação e a justificativa.

## Desafios técnicos

Preservar rastreabilidade durante ajustes manuais, distinguir inconsistência de ambiguidade e manter dados de exemplo separados de referências fiscais de produção.

## Competências aplicadas

Normalização, processamento em lote, tratamento de exceções, integridade, revisão humana e exportação estruturada.

## Funcionalidades

CSV importável de planilhas, resultados por linha, regras sintéticas, planilha de decisões, validação da versão e exportação com proteção de fórmulas.

## Instalação e execução

Use Python 3.12.

```sh
python3 fiscal.py exemplos/fiscal-ficticio.csv ./fila.csv
```

Para revisar uma linha, crie um CSV com cabeçalho `identificador,classe,justificativa` e informe-o com `--revisoes`. Grave a nova fila em um caminho diferente.

## Testes

A suíte `python3 -m unittest -v` cobre o exercício original, o fluxo fiscal fictício, a reimportação de decisões e a recusa de revisão obsoleta.

## Limitações

Ferramenta demonstrativa sem validade tributária. A entrada é CSV UTF-8. A demonstração não usa planilhas reais, tabelas de clientes ou gravação em ERP.

## Possíveis evoluções

Gerar a planilha de revisão pela interface e adicionar comparações por versão de importação.

Ícones de tecnologias do Devicon 2.18.0. [Licença dos ícones](assets/LICENSE-DEVICON.txt)
