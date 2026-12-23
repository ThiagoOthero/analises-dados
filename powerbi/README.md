# Painéis em Power BI

Dois painéis sobre os mesmos dados fictícios das análises em Python. Estão no formato de projeto do Power BI (PBIP), em que o modelo e o relatório são texto: dá para ler cada medida DAX aqui mesmo.

Para abrir, baixe o repositório, abra o `.pbip` no Power BI Desktop e clique em **Atualizar agora**. Os dados vêm dos CSVs deste repositório, por acesso anônimo.

## RH

[Medidas](rh/rh.SemanticModel/definition/tables/Medidas.tmdl) e [projeto](rh)

![Painel de pessoas](../docs/painel_rh.png)

O turnover usa sempre os últimos 12 meses, então a linha não sobe e desce por causa de um mês isolado:

```dax
Turnover 12 meses =
VAR ultimos = DATESINPERIOD(Calendario[Data], MAX(Calendario[Data]), -12, MONTH)
RETURN
    IF(
        COUNTROWS(ultimos) >= 365,
        DIVIDE(CALCULATE([Saídas], ultimos), CALCULATE([Quadro médio], ultimos))
    )
```

## Estoque

[Medidas](estoque/estoque.SemanticModel/definition/tables/Medidas.tmdl), [classe ABC](estoque/estoque.SemanticModel/definition/tables/Produtos.tmdl) e [projeto](estoque)

![Painel de estoque](../docs/painel_estoque.png)

Saldo não se soma entre dias, por isso vale o do último dia do período:

```dax
Saldo = CALCULATE(SUM(Saldo[saldo]), LASTDATE(Saldo[data]))
```

O ponto de pedido cobre a demanda durante o prazo do fornecedor mais um estoque de segurança, maior para os produtos da classe A:

```dax
Ponto de pedido =
IF(
    HASONEVALUE(Produtos[produto]),
    VAR prazo = SELECTEDVALUE(Produtos[prazo_dias])
    VAR nivel = SWITCH(SELECTEDVALUE(Produtos[classe]), "A", 0.98, "B", 0.95, 0.90)
    VAR seguranca = NORM.S.INV(nivel) * [Desvio diário] * SQRT(prazo)
    RETURN
        ROUNDUP([Demanda diária] * prazo + seguranca, 0)
)
```

O saldo é o de uma empresa que repõe tudo com a regra de 30 dias. O painel usa a demanda recente, dos últimos 90 dias; o [notebook](../estoque/reposicao.ipynb) calcula a regra com 2024 para testar em 2025, então as classes e os pontos de pedido não são os mesmos.
