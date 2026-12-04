"""Definição da rede bayesiana do farol de bicicleta movido a dínamo.

Este módulo é a *fonte única* dos dados do modelo (estados, pais e CPTs).
Tanto a inferência manual quanto a rede do pgmpy são construídas a partir
das tabelas daqui, o que evita divergências entre as duas implementações.

Convenções
----------
* Estados binários sempre na ordem ["t", "f"]; Str em ["dry", "wet", "snow_covered"].
* Para cada variável com pais, os pais são listados na ordem oficial do
  enunciado. Em particular, Li tem pais (V, B, K) -- NESSA ordem.
* As tabelas guardam apenas P(var = t | pais); P(var = f | pais) é obtida pelo
  complemento (1 - p). Str é a única variável não binária e guarda a
  distribuição inteira.
"""
from itertools import product
from fractions import Fraction

# --------------------------------------------------------------------------
# Estrutura
# --------------------------------------------------------------------------
ESTADOS = {
    "Str": ["dry", "wet", "snow_covered"],
    "Flw": ["t", "f"],
    "R": ["t", "f"],
    "V": ["t", "f"],
    "B": ["t", "f"],
    "K": ["t", "f"],
    "Li": ["t", "f"],
}

# Pais de cada variável (a ordem importa: é a ordem das colunas das CPTs).
PAIS = {
    "Str": (),
    "Flw": (),
    "B": (),
    "K": (),
    "R": ("Str", "Flw"),
    "V": ("R",),
    "Li": ("V", "B", "K"),
}

# Ordem topológica (pais sempre antes dos filhos).
ORDEM_TOPOLOGICA = ["Str", "Flw", "B", "K", "R", "V", "Li"]

ARESTAS = [
    ("Str", "R"),
    ("Flw", "R"),
    ("R", "V"),
    ("V", "Li"),
    ("B", "Li"),
    ("K", "Li"),
]

# --------------------------------------------------------------------------
# Probabilidades oficiais
# --------------------------------------------------------------------------
# Distribuição a priori de Str (única variável não binária).
P_STR = {"dry": 0.50, "wet": 0.30, "snow_covered": 0.20}

# P(var = t) para as raízes binárias.
P_T_RAIZES = {"Flw": 0.20, "B": 0.90, "K": 0.85}

# P(R = t | Str, Flw)  -- chave: (Str, Flw)
P_R_T = {
    ("dry", "f"): 0.02,
    ("dry", "t"): 0.60,
    ("wet", "f"): 0.10,
    ("wet", "t"): 0.75,
    ("snow_covered", "f"): 0.30,
    ("snow_covered", "t"): 0.90,
}

# P(V = t | R)  -- chave: (R,)
P_V_T = {
    ("t",): 0.05,
    ("f",): 0.90,
}

# P(Li = t | V, B, K)  -- chave: (V, B, K); ordem oficial das colunas.
P_LI_T = {
    ("t", "t", "t"): 0.99,
    ("t", "t", "f"): 0.01,
    ("t", "f", "t"): 0.01,
    ("t", "f", "f"): 0.001,
    ("f", "t", "t"): 0.30,
    ("f", "t", "f"): 0.005,
    ("f", "f", "t"): 0.005,
    ("f", "f", "f"): 0.0,
}

_P_T_CONDICIONAL = {"R": P_R_T, "V": P_V_T, "Li": P_LI_T}


def numero(x, exato=False):
    """Converte um valor das tabelas para float ou Fraction exata.

    Fraction(str(x)) usa a representação decimal escrita no código (ex.: 0.99
    vira 99/100), de modo que as contas exatas reproduzem as do enunciado.
    """
    return Fraction(str(x)) if exato else float(x)


def combinacoes_pais(var):
    """Todas as combinações de estados dos pais de `var`, na ordem das colunas
    (o primeiro pai varia mais devagar, o último mais depressa)."""
    return list(product(*[ESTADOS[p] for p in PAIS[var]]))


def cpt(var, exato=False):
    """CPT completa de `var` como {tupla_de_estados_dos_pais: {estado: prob}}.

    Para variáveis sem pais a chave é a tupla vazia ().
    P(var=f | ...) é calculada como 1 - P(var=t | ...).
    """
    if var == "Str":
        return {(): {s: numero(p, exato) for s, p in P_STR.items()}}
    if var in P_T_RAIZES:
        pt = numero(P_T_RAIZES[var], exato)
        return {(): {"t": pt, "f": 1 - pt}}
    tabela = _P_T_CONDICIONAL[var]
    saida = {}
    for pais in combinacoes_pais(var):
        pt = numero(tabela[pais], exato)
        saida[pais] = {"t": pt, "f": 1 - pt}
    return saida


def matriz_valores(var, exato=False):
    """Matriz no layout do TabularCPD do pgmpy.

    Linhas = estados de `var` (na ordem de ESTADOS[var]); colunas = combinações
    dos pais na ordem de `combinacoes_pais` (primeiro pai = varia mais devagar).
    """
    tabela = cpt(var, exato)
    colunas = combinacoes_pais(var)
    return [[tabela[c][estado] for c in colunas] for estado in ESTADOS[var]]


def validar_cpts(tolerancia=1e-12):
    """Verifica se toda coluna de toda CPT soma 1 e se as probabilidades
    estão em [0, 1]. Levanta ValueError se houver problema."""
    for var in ORDEM_TOPOLOGICA:
        for pais, dist in cpt(var).items():
            soma = sum(dist.values())
            if abs(soma - 1.0) > tolerancia:
                raise ValueError(f"CPT de {var} com pais {pais} soma {soma}")
            if any(p < 0 or p > 1 for p in dist.values()):
                raise ValueError(f"CPT de {var} com pais {pais} fora de [0,1]")
    return True


# --------------------------------------------------------------------------
# Rede do pgmpy
# --------------------------------------------------------------------------
def pgmpy_disponivel():
    """True se o pgmpy (>= 1.0, com DiscreteBayesianNetwork) pode ser importado."""
    try:
        from pgmpy.models import DiscreteBayesianNetwork  # noqa: F401
        return True
    except Exception:
        return False


def construir_rede():
    """Constrói e valida a DiscreteBayesianNetwork do pgmpy (>= 1.0).

    Os valores de cada TabularCPD são gerados a partir de `matriz_valores`,
    portanto a ordem de colunas é a mesma das tabelas oficiais.
    """
    from pgmpy.models import DiscreteBayesianNetwork
    from pgmpy.factors.discrete import TabularCPD

    modelo = DiscreteBayesianNetwork(ARESTAS)
    cpds = []
    for var in ORDEM_TOPOLOGICA:
        pais = list(PAIS[var])
        kwargs = dict(
            variable=var,
            variable_card=len(ESTADOS[var]),
            values=matriz_valores(var),
            state_names={v: ESTADOS[v] for v in [var] + pais},
        )
        if pais:
            kwargs["evidence"] = pais
            kwargs["evidence_card"] = [len(ESTADOS[p]) for p in pais]
        cpds.append(TabularCPD(**kwargs))
    modelo.add_cpds(*cpds)
    if not modelo.check_model():
        raise ValueError("pgmpy: check_model() retornou False")
    return modelo


if __name__ == "__main__":
    validar_cpts()
    print("CPTs normalizadas.")
    if pgmpy_disponivel():
        m = construir_rede()
        print("Rede pgmpy válida. Arestas:", sorted(m.edges()))
    else:
        print("pgmpy não instalado; apenas as CPTs foram validadas.")
