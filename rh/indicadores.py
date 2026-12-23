"""Indicadores de RH: quadro, turnover, permanência e absenteísmo."""
import pandas as pd


def quadro_mensal(funcionarios, meses):
    """Uma linha por mês e área: ativos no começo e no fim, admissões e saídas."""
    linhas = []
    for mes in meses:
        inicio, fim = mes.start_time.normalize(), mes.end_time.normalize()
        f = funcionarios
        grupos = pd.DataFrame({
            "area": f["area"],
            "inicio": (f["admissao"] < inicio) & ~(f["desligamento"] < inicio),
            "fim": (f["admissao"] <= fim) & ~(f["desligamento"] <= fim),
            "admissoes": f["admissao"].between(inicio, fim),
            "saidas": f["desligamento"].between(inicio, fim),
        }).groupby("area").sum()
        linhas.append(grupos.assign(mes=mes).reset_index())
    return pd.concat(linhas, ignore_index=True)


def turnover_12m(quadro):
    """Saídas dos últimos 12 meses sobre o quadro médio do mesmo período, em %."""
    por_mes = quadro.groupby("mes")[["inicio", "fim", "saidas"]].sum()
    medio = (por_mes["inicio"] + por_mes["fim"]) / 2
    return (100 * por_mes["saidas"].rolling(12).sum() / medio.rolling(12).mean()).dropna()


def permanencia(funcionarios, ate):
    """Kaplan-Meier: chance de continuar na empresa depois de t dias.

    Quem ainda está ativo entra na conta até a data de corte, em vez de ser descartado.
    """
    saiu = funcionarios["desligamento"].notna()
    dias = (funcionarios["desligamento"].fillna(ate) - funcionarios["admissao"]).dt.days
    tabela = pd.DataFrame({"dias": dias, "saiu": saiu}).groupby("dias")["saiu"].agg(["sum", "count"])
    em_risco = tabela["count"][::-1].cumsum()[::-1]
    return (1 - tabela["sum"] / em_risco).cumprod()


def absenteismo(ausencias, funcionarios, inicio, fim):
    """Dias ausentes sobre dias úteis contratados, por área, em %."""
    entrada = funcionarios["admissao"].clip(lower=inicio)
    saida = funcionarios["desligamento"].fillna(fim).clip(upper=fim)
    uteis = pd.Series([len(pd.bdate_range(a, b)) for a, b in zip(entrada, saida)], index=funcionarios.index)
    contratados = uteis.groupby(funcionarios["area"]).sum()
    no_periodo = ausencias[ausencias["data"].between(inicio, fim)].merge(funcionarios[["matricula", "area"]], on="matricula")
    return (100 * no_periodo.groupby("area")["dias"].sum() / contratados).fillna(0).sort_values(ascending=False)
