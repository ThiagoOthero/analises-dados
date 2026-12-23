"""Visual dos gráficos."""
import matplotlib.pyplot as plt

AZUL, ROSA, CINZA = "#3F6FE0", "#D6447F", "#A3A9BA"

plt.rcParams.update({
    "figure.figsize": (9, 3.8), "figure.dpi": 110, "figure.facecolor": "white", "font.size": 10.5,
    "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False, "axes.edgecolor": "#C9CDD8",
    "axes.titlelocation": "left", "axes.titleweight": "bold", "axes.titlepad": 14, "axes.axisbelow": True,
    "axes.grid": True, "axes.grid.axis": "y", "grid.color": "#E8EAF0", "xtick.major.size": 0, "ytick.major.size": 0,
    "lines.linewidth": 2,
})


def br(valor, casas=0):
    """1234.5 -> 1.234,5"""
    return f"{valor:,.{casas}f}".translate(str.maketrans(",.", ".,"))
