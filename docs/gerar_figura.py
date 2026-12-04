"""Gera docs/rede_com_cpts.png: a rede bayesiana com a CPT de cada nó.

Uso (a partir da raiz do projeto):  python docs/gerar_figura.py
Requer matplotlib. Todos os valores vêm de src/rede.py (nada é digitado aqui).
"""
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402

from src import rede  # noqa: E402


def g(x):
    return f"{x:g}"


def caixa(ax, x, y, w, h, titulo, linhas, cor):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                                fc=cor, ec="#333333", lw=1.1))
    ax.text(x + w / 2, y + h - 0.13, titulo, ha="center", va="top", fontsize=8.5, fontweight="bold")
    ax.text(x + 0.1, y + h - 0.42, "\n".join(linhas), ha="left", va="top",
            fontsize=6.6, family="DejaVu Sans Mono", linespacing=1.28)


def seta(ax, a, b):
    ax.annotate("", xy=b, xytext=a, arrowprops=dict(arrowstyle="-|>", lw=1.4, color="#222222"))


def main():
    fig, ax = plt.subplots(figsize=(7.5, 9.6))
    ax.set_xlim(0, 7.5)
    ax.set_ylim(0, 9.6)
    ax.axis("off")

    # raízes -------------------------------------------------------------
    p = rede.cpt("Str")[()]
    caixa(ax, 0.1, 8.1, 1.75, 1.2, "Str (rua)",
          ["P(dry)  = " + g(p["dry"]), "P(wet)  = " + g(p["wet"]), "P(snow) = " + g(p["snow_covered"])],
          "#EAF1FB")
    for var, x, w, nome, cor in (("Flw", 1.95, 1.8, "Flw (volante gasto)", "#EAF1FB"),
                                 ("B", 4.35, 1.55, "B (lâmpada ok)", "#E6F7F3"),
                                 ("K", 6.0, 1.4, "K (cabo ok)", "#E6F7F3")):
        t = rede.cpt(var)[()]["t"]
        caixa(ax, x, 8.1, w, 1.2, nome, [f"P({var}=t) = {g(t)}", f"P({var}=f) = {g(1 - t)}"], cor)

    # R ------------------------------------------------------------------
    r = rede.cpt("R")
    lin = ["Str  Flw  P(R=t)"] + [f"{s[:4]:<4} {f}    {g(r[(s, f)]['t'])}"
                                 for (s, f) in rede.combinacoes_pais("R")]
    caixa(ax, 0.4, 5.5, 2.2, 2.0, "R (dínamo desliza)", lin, "#FFF8E1")

    # V ------------------------------------------------------------------
    v = rede.cpt("V")
    caixa(ax, 0.4, 3.65, 2.2, 1.35, "V (dínamo dá tensão)",
          ["R   P(V=t)", f"t   {g(v[('t',)]['t'])}", f"f   {g(v[('f',)]['t'])}"], "#FDECEC")

    # Li -----------------------------------------------------------------
    li = rede.cpt("Li")
    lin = ["V B K  P(Li=t)"] + [f"{a} {b} {c}  {g(li[(a, b, c)]['t'])}"
                                for (a, b, c) in rede.combinacoes_pais("Li")]
    caixa(ax, 2.7, 0.4, 2.2, 2.35, "Li (luz acesa)", lin, "#E9F8EC")

    # arestas ------------------------------------------------------------
    seta(ax, (0.95, 8.1), (1.2, 7.5))      # Str -> R
    seta(ax, (2.85, 8.1), (2.1, 7.5))      # Flw -> R
    seta(ax, (1.5, 5.5), (1.5, 5.0))       # R -> V
    seta(ax, (1.8, 3.65), (3.2, 2.75))     # V -> Li
    seta(ax, (5.1, 8.1), (4.5, 2.75))      # B -> Li
    seta(ax, (6.7, 8.1), (4.8, 2.75))      # K -> Li

    ax.text(2.95, 6.9, "P(var=f | pais) =\n1 − P(var=t | pais)\n\nLi: colunas (V, B, K)\n\nSem aresta Str → Li:\nStr chega a Li só por R → V",
            fontsize=7.2, va="top", color="#333333")
    ax.text(3.75, 9.57, "Rede bayesiana do farol a dínamo, com as CPTs", ha="center", va="top",
            fontsize=9, fontweight="bold")
    fig.savefig(RAIZ / "docs" / "rede_com_cpts.png", dpi=170, bbox_inches="tight")
    print("Gerado: docs/rede_com_cpts.png")


if __name__ == "__main__":
    main()
