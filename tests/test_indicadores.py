import pandas as pd
import pytest

from estoque.politica import curva_abc, ponto_de_pedido, simular
from rh.indicadores import absenteismo, permanencia, quadro_mensal, turnover_12m


def equipe(*linhas):
    f = pd.DataFrame(linhas, columns=["matricula", "area", "admissao", "desligamento"])
    return f.assign(admissao=pd.to_datetime(f["admissao"]), desligamento=pd.to_datetime(f["desligamento"]))


def test_quadro_fecha_com_admissoes_e_saidas():
    f = equipe((1, "TI", "2024-01-01", None), (2, "TI", "2024-02-10", None), (3, "TI", "2023-05-01", "2024-02-20"),
               (4, "TI", "2024-02-05", "2024-02-25"))
    q = quadro_mensal(f, pd.period_range("2024-02", "2024-02", freq="M")).iloc[0]
    assert (q["inicio"], q["admissoes"], q["saidas"], q["fim"]) == (2, 2, 2, 2)


def test_turnover_de_12_meses():
    f = equipe(*[(i, "TI", "2020-01-01", "2024-06-30" if i == 0 else None) for i in range(10)])
    t = turnover_12m(quadro_mensal(f, pd.period_range("2024-01", "2024-12", freq="M")))
    assert len(t) == 1
    assert t.iloc[0] == pytest.approx(100 / (113.5 / 12))


def test_permanencia_conta_quem_ainda_esta_ativo():
    f = equipe((1, "TI", "2024-01-01", "2024-01-11"), (2, "TI", "2024-01-01", None),
               (3, "TI", "2024-01-01", "2024-01-31"), (4, "TI", "2024-01-16", None))
    p = permanencia(f, pd.Timestamp("2024-02-05"))
    assert p[10] == pytest.approx(3 / 4)
    assert p[30] == pytest.approx(3 / 4 * 1 / 2)


def test_absenteismo():
    f = equipe((1, "TI", "2020-01-01", None))
    a = pd.DataFrame({"matricula": [1], "data": [pd.Timestamp("2024-01-03")], "dias": [1]})
    r = absenteismo(a, f, pd.Timestamp("2024-01-01"), pd.Timestamp("2024-01-12"))
    assert r["TI"] == pytest.approx(10)


def test_abc_item_que_cruza_80_fica_em_a():
    assert curva_abc(pd.Series({"p": 70, "q": 20, "r": 6, "s": 4})).to_dict() == {"p": "A", "q": "A", "r": "B", "s": "C"}


def test_ponto_de_pedido_sem_variacao_nao_tem_seguranca():
    assert ponto_de_pedido(pd.Series([5] * 30), prazo=7, nivel=0.95) == 35


def test_simulacao_repoe_a_tempo_e_perde_venda_quando_falta():
    assert simular([5] * 60, prazo=3, ponto=20, lote=20)["atendido"] == 300
    pouco = simular([5] * 60, prazo=10, ponto=5, lote=10)
    assert pouco["atendido"] < pouco["demanda"]
