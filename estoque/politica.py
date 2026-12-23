"""Classificação ABC/XYZ, ponto de pedido e simulação da reposição."""
from math import ceil, sqrt
from statistics import NormalDist

import pandas as pd


def curva_abc(valor):
    """A até 80% do valor acumulado, B até 95%, C o resto. O item que cruza o limite fica na classe de cima."""
    ordenado = valor.sort_values(ascending=False)
    antes = (ordenado.cumsum() - ordenado) / ordenado.sum()
    return pd.cut(antes, [-1, 0.80 - 1e-9, 0.95 - 1e-9, 1], labels=list("ABC")).astype(str)


def curva_xyz(semanal):
    """X vende de forma estável, Z em picos. Usa o coeficiente de variação das vendas por semana."""
    variacao = semanal.std() / semanal.mean()
    return pd.cut(variacao, [-1, 0.35, 0.70, float("inf")], labels=list("XYZ")).astype(str)


def ponto_de_pedido(diaria, prazo, nivel):
    """Demanda média durante o prazo mais o estoque de segurança para o nível de serviço."""
    seguranca = NormalDist().inv_cdf(nivel) * diaria.std() * sqrt(prazo)
    return ceil(diaria.mean() * prazo + seguranca)


def percorrer(demanda, prazo, ponto, lote):
    """Percorre os dias: chega o pedido, vende, e pede um lote quando o estoque mais o que está a caminho
    cai até o ponto. Venda sem estoque é perdida. Devolve vendido, saldo e a caminho no fim de cada dia."""
    estoque, a_caminho = ponto + lote, {}
    for dia, pedida in enumerate(demanda):
        estoque += a_caminho.pop(dia, 0)
        vendida = min(estoque, pedida)
        estoque -= vendida
        while estoque + sum(a_caminho.values()) <= ponto:
            a_caminho[dia + prazo] = a_caminho.get(dia + prazo, 0) + lote
        yield vendida, estoque, sum(a_caminho.values())


def simular(demanda, prazo, ponto, lote):
    """Resume a simulação de um produto."""
    dias = list(percorrer(demanda, prazo, ponto, lote))
    return {"demanda": int(sum(demanda)), "atendido": int(sum(d[0] for d in dias)),
            "estoque_medio": sum(d[1] for d in dias) / len(dias)}
