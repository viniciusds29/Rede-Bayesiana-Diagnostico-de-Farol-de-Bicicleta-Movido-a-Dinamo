"""Inferência exata "à mão" (sem pgmpy) na rede do farol de bicicleta.

Duas abordagens independentes entre si:

1. `p_v_dado_str` -- a dedução analítica do enunciado (e): marginaliza Flw para
   obter P(R | Str) e depois marginaliza R para obter P(V | Str).
2. `consulta` -- enumeração geral sobre a distribuição conjunta
   P(Str,Flw,B,K,R,V,Li) = Π P(X | pais(X)).

Ambas calculam os valores a partir das CPTs; nenhum resultado é fixado no código.
Com `exato=True` usa-se aritmética racional (fractions.Fraction).
"""
from itertools import product

from .rede import ESTADOS, ORDEM_TOPOLOGICA, PAIS, cpt


def probabilidade_conjunta(atribuicao, exato=False):
    """P(atribuição completa) = produto das probabilidades condicionais."""
    p = 1 if exato else 1.0
    for var in ORDEM_TOPOLOGICA:
        chave = tuple(atribuicao[pai] for pai in PAIS[var])
        p *= cpt(var, exato)[chave][atribuicao[var]]
    return p


def todas_atribuicoes():
    """Gera todas as 3·2^6 = 192 atribuições completas."""
    estados = [ESTADOS[v] for v in ORDEM_TOPOLOGICA]
    for combo in product(*estados):
        yield dict(zip(ORDEM_TOPOLOGICA, combo))


def consulta(var, evidencia=None, exato=False):
    """P(var | evidencia) por enumeração da conjunta.

    `evidencia` é um dict {variável: estado}. Retorna {estado: probabilidade}.
    """
    evidencia = evidencia or {}
    zero = 0 if exato else 0.0
    total = {estado: zero for estado in ESTADOS[var]}
    for atrib in todas_atribuicoes():
        if any(atrib[k] != v for k, v in evidencia.items()):
            continue
        total[atrib[var]] += probabilidade_conjunta(atrib, exato)
    norma = sum(total.values())
    if norma == 0:
        raise ValueError(f"Evidência {evidencia} tem probabilidade zero")
    return {estado: p / norma for estado, p in total.items()}


def p_r_dado_str(str_val, exato=False):
    """P(R | Str) = Σ_Flw P(R | Str, Flw) · P(Flw)   (Str ⟂ Flw)."""
    p_flw = cpt("Flw", exato)[()]
    p_r = cpt("R", exato)
    saida = {r: 0 if exato else 0.0 for r in ESTADOS["R"]}
    for flw, pf in p_flw.items():
        for r in ESTADOS["R"]:
            saida[r] += p_r[(str_val, flw)][r] * pf
    return saida


def p_v_dado_str(str_val, exato=False):
    """P(V | Str) = Σ_R P(V | R) · P(R | Str)   (P(V | R, Str) = P(V | R))."""
    pr = p_r_dado_str(str_val, exato)
    p_v = cpt("V", exato)
    saida = {v: 0 if exato else 0.0 for v in ESTADOS["V"]}
    for r, p_r in pr.items():
        for v in ESTADOS["V"]:
            saida[v] += p_v[(r,)][v] * p_r
    return saida


def max_diferenca_independencia(x, y, z=(), exato=False):
    """Maior |P(x | y, z) - P(x | z)| sobre todos os valores de y e z.

    Retorna 0 se (e somente se) x ⟂ y | z nas CPTs. `z` é uma tupla de
    variáveis condicionantes (vazia = independência marginal).
    """
    z = tuple(z)
    maior = 0
    for z_vals in product(*[ESTADOS[v] for v in z]):
        ev_z = dict(zip(z, z_vals))
        base = consulta(x, ev_z, exato)
        for y_val in ESTADOS[y]:
            cond = consulta(x, {**ev_z, y: y_val}, exato)
            for estado in ESTADOS[x]:
                maior = max(maior, abs(cond[estado] - base[estado]))
    return maior


if __name__ == "__main__":
    for s in ESTADOS["Str"]:
        print(s, p_v_dado_str(s), consulta("V", {"Str": s}))
