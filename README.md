# analises-dados

[![testes](https://github.com/ThiagoOthero/analises-dados/actions/workflows/testes.yml/badge.svg)](https://github.com/ThiagoOthero/analises-dados/actions/workflows/testes.yml)

Análises de RH e de estoque em Python e painéis em Power BI. Os dados são fictícios e gerados pelo próprio projeto.

## [RH: quem sai, quando e de onde](rh/turnover.ipynb)

Turnover em 12 meses, curva de permanência e absenteísmo por área. De cada 100 admitidos, 40 não completam um ano.

[![Curva de permanência por grupo de áreas](docs/permanencia.png)](rh/turnover.ipynb)

## [Estoque: quando repor cada produto](estoque/reposicao.ipynb)

Classificação ABC/XYZ e ponto de pedido por produto, comparados com a regra de "30 dias para tudo". Calculada com 2024 e testada em 2025, a reposição por produto cortou a venda perdida pela metade, com 26% menos estoque.

[![Venda perdida e estoque médio nas duas regras](docs/reposicao.png)](estoque/reposicao.ipynb)

## [Painéis em Power BI](powerbi)

Quadro, turnover e absenteísmo no de RH; valor em estoque, cobertura, venda perdida e o que repor agora no de estoque. As medidas DAX estão em texto, com exemplos comentados.

[![Painel de estoque em Power BI](docs/painel_estoque.png)](powerbi)

## Rodar

```bash
pip install -r requirements.txt
python gerar_dados.py     # opcional, os dados já estão no repositório
python -m pytest
jupyter lab
```

Os cálculos ficam em [rh/indicadores.py](rh/indicadores.py) e [estoque/politica.py](estoque/politica.py), separados dos notebooks para poderem ser testados.
