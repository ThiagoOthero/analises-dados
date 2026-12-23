"""Gera os dados fictícios de RH e de estoque. A semente é fixa: roda sempre igual."""
from math import ceil
from pathlib import Path

import numpy as np
import pandas as pd

from estoque.politica import percorrer

PASTA = Path(__file__).parent
INICIO, FIM = pd.Timestamp("2023-01-01"), pd.Timestamp("2025-12-31")

# área: (pessoas, salário médio, risco mensal de saída, faltas por ano)
AREAS = {
    "Operações": (130, 2600, 0.020, 6.5),
    "Logística": (80, 2900, 0.024, 7.0),
    "Comercial": (60, 4200, 0.017, 3.5),
    "Administrativo": (40, 4000, 0.009, 3.0),
    "TI": (25, 7800, 0.012, 2.0),
}


def gerar_rh():
    sorteio = np.random.default_rng(7)
    pessoas, ausencias = [], []

    def admitir(area, admissao):
        _, salario, risco, faltas = AREAS[area]
        saida, tipo = pd.NaT, None
        inicio = max(admissao, INICIO)
        mes = pd.Timestamp(inicio.year, inicio.month, 1)
        while mes <= FIM:
            casa = (mes - admissao).days / 30.4
            # quem acabou de entrar sai mais
            fator = 2.6 if casa < 3 else 1.6 if casa < 12 else 0.7
            if sorteio.random() < risco * fator:
                dia = mes + pd.Timedelta(days=int(sorteio.integers(0, 28)))
                if dia > inicio:
                    saida, tipo = dia, "Pedido" if sorteio.random() < 0.6 else "Empresa"
                    break
            mes += pd.offsets.MonthBegin(1)
        matricula = len(pessoas) + 1
        pessoas.append([matricula, area, round(salario * sorteio.lognormal(0, 0.18), -1), admissao, saida, tipo])
        fim = saida if pd.notna(saida) else FIM
        for _ in range(sorteio.poisson(faltas / 2 * (fim - inicio).days / 365)):
            data = inicio + pd.Timedelta(days=int(sorteio.integers(0, (fim - inicio).days + 1)))
            if data.weekday() < 5:
                ausencias.append([matricula, data, int(sorteio.choice([1, 1, 1, 2, 3, 5])),
                                  sorteio.choice(["Atestado", "Falta", "Licença"], p=[0.68, 0.24, 0.08])])
        if pd.notna(saida):  # a vaga é reposta de 10 a 60 dias depois
            reposicao = saida + pd.Timedelta(days=int(sorteio.integers(10, 61)))
            if reposicao <= FIM:
                admitir(area, reposicao)

    for area, (vagas, *_) in AREAS.items():
        for _ in range(vagas):
            admitir(area, INICIO - pd.Timedelta(days=int(sorteio.integers(1, 2500))))

    funcionarios = pd.DataFrame(pessoas, columns=["matricula", "area", "salario", "admissao", "desligamento", "tipo_desligamento"])
    faltas = pd.DataFrame(ausencias, columns=["matricula", "data", "dias", "motivo"]).sort_values(["data", "matricula"])
    return funcionarios, faltas


def gerar_estoque():
    sorteio = np.random.default_rng(11)
    dias = pd.date_range("2024-01-01", FIM)
    nomes = {"Escritório": ["Cadeira", "Mesa", "Luminária", "Suporte"], "Informática": ["Monitor", "Teclado", "Mouse", "Headset"],
             "Embalagem": ["Caixa", "Fita", "Etiqueta"], "Limpeza": ["Detergente", "Papel toalha", "Desinfetante"]}
    custo = {"Escritório": (90, 600), "Informática": (40, 700), "Embalagem": (4, 45), "Limpeza": (3, 30)}
    produtos, demandas = [], []
    for categoria, itens in nomes.items():
        for nome in itens:
            for modelo in ("Básico", "Plus", "Pro"):
                codigo = f"P{len(produtos) + 1:03}"
                valor = round(sorteio.uniform(*custo[categoria]), 2)
                produtos.append([codigo, f"{nome} {modelo}", categoria, valor, round(valor * sorteio.uniform(1.35, 1.8), 2),
                                 int(sorteio.choice([5, 7, 10, 15, 21, 30]))])
                media = min(sorteio.lognormal(1.4, 0.9), 40)
                sazonal = 1 + 0.25 * np.sin(2 * np.pi * (dias.day_of_year.to_numpy() - 200) / 365)
                ritmo = media * sazonal * np.where(dias.day_of_week < 5, 1.25, 0.35)
                dispersao = sorteio.choice([12, 3, 0.35])  # do produto estável ao que vende em picos
                vendas = sorteio.poisson(ritmo * sorteio.gamma(dispersao, 1 / dispersao, len(dias)))
                demandas.append(pd.DataFrame({"data": dias, "produto": codigo, "quantidade": vendas}))
    produtos = pd.DataFrame(produtos, columns=["produto", "descricao", "categoria", "custo", "preco", "prazo_dias"])
    demanda = pd.concat(demandas)
    return produtos, demanda[demanda["quantidade"] > 0].sort_values(["data", "produto"])


def gerar_saldo(produtos, demanda):
    """Saldo diário de 2025 com a regra atual: repor quando sobram 30 dias da venda média de 2024."""
    diaria = (demanda.pivot(index="data", columns="produto", values="quantidade")
              .reindex(pd.date_range("2024-01-01", FIM)).fillna(0).astype(int))
    partes = []
    for produto, prazo in zip(produtos["produto"], produtos["prazo_dias"]):
        media, ano = diaria.loc[:"2024", produto].mean(), diaria.loc["2025":, produto]
        dias = percorrer(ano, prazo, ceil(30 * media), max(1, ceil(15 * media)))
        partes.append(pd.DataFrame(dias, columns=["vendido", "saldo", "a_caminho"]).assign(data=ano.index, produto=produto))
    return pd.concat(partes)[["data", "produto", "vendido", "saldo", "a_caminho"]].sort_values(["data", "produto"])


if __name__ == "__main__":
    funcionarios, ausencias = gerar_rh()
    produtos, demanda = gerar_estoque()
    for pasta, nome, tabela in [("rh", "funcionarios", funcionarios), ("rh", "ausencias", ausencias),
                                ("estoque", "produtos", produtos), ("estoque", "demanda", demanda),
                                ("estoque", "saldo", gerar_saldo(produtos, demanda))]:
        destino = PASTA / pasta / "dados"
        destino.mkdir(exist_ok=True)
        tabela.to_csv(destino / f"{nome}.csv", index=False)
        print(f"{pasta}/{nome}: {len(tabela)} linhas")
