"""Testes do Trabalho B (rede bayesiana do farol de bicicleta).

Compatível com `python -m unittest` e com `pytest`. Os testes que dependem do
pgmpy são pulados (skip) se o pacote não estiver instalado.

Os números oficiais abaixo são digitados de novo, de forma independente de
src/rede.py, para que um erro de digitação no modelo seja detectado.
"""
import sys
import unittest
from fractions import Fraction
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from src import inferencia_manual as im          # noqa: E402
from src import rede                              # noqa: E402

# ---- valores oficiais (cópia independente) --------------------------------
OFICIAL_LI = {  # (V, B, K) -> P(Li=t)
    ("t", "t", "t"): "0.99", ("t", "t", "f"): "0.01",
    ("t", "f", "t"): "0.01", ("t", "f", "f"): "0.001",
    ("f", "t", "t"): "0.3", ("f", "t", "f"): "0.005",
    ("f", "f", "t"): "0.005", ("f", "f", "f"): "0",
}
OFICIAL_R = {  # (Str, Flw) -> P(R=t)
    ("dry", "f"): "0.02", ("dry", "t"): "0.6",
    ("wet", "f"): "0.1", ("wet", "t"): "0.75",
    ("snow_covered", "f"): "0.3", ("snow_covered", "t"): "0.9",
}
PGMPY_OK = rede.pgmpy_disponivel()


class TestEstrutura(unittest.TestCase):
    def test_nos(self):
        self.assertEqual(set(rede.ESTADOS), {"Str", "Flw", "R", "V", "B", "K", "Li"})
        self.assertEqual(rede.ESTADOS["Str"], ["dry", "wet", "snow_covered"])
        for v in ("Flw", "R", "V", "B", "K", "Li"):
            self.assertEqual(rede.ESTADOS[v], ["t", "f"])

    def test_arestas(self):
        esperado = {("Str", "R"), ("Flw", "R"), ("R", "V"),
                    ("V", "Li"), ("B", "Li"), ("K", "Li")}
        self.assertEqual(set(rede.ARESTAS), esperado)
        self.assertEqual(len(rede.ARESTAS), 6)

    def test_nao_ha_aresta_str_li(self):
        self.assertNotIn(("Str", "Li"), rede.ARESTAS)
        self.assertNotIn("Str", rede.PAIS["Li"])

    def test_pais_consistentes_com_arestas(self):
        derivadas = {(p, v) for v, ps in rede.PAIS.items() for p in ps}
        self.assertEqual(derivadas, set(rede.ARESTAS))

    def test_ordem_dos_pais(self):
        self.assertEqual(rede.PAIS["Li"], ("V", "B", "K"))
        self.assertEqual(rede.PAIS["R"], ("Str", "Flw"))
        self.assertEqual(rede.PAIS["V"], ("R",))

    def test_aciclica_e_ordem_topologica(self):
        pos = {v: i for i, v in enumerate(rede.ORDEM_TOPOLOGICA)}
        self.assertEqual(set(pos), set(rede.ESTADOS))
        for pai, filho in rede.ARESTAS:
            self.assertLess(pos[pai], pos[filho])


class TestCPTs(unittest.TestCase):
    def test_normalizacao_float(self):
        self.assertTrue(rede.validar_cpts())

    def test_normalizacao_exata(self):
        for var in rede.ORDEM_TOPOLOGICA:
            for pais, dist in rede.cpt(var, exato=True).items():
                self.assertEqual(sum(dist.values()), 1, (var, pais))

    def test_priors(self):
        self.assertEqual(rede.cpt("Str", True)[()],
                         {"dry": Fraction("0.5"), "wet": Fraction("0.3"),
                          "snow_covered": Fraction("0.2")})
        self.assertEqual(rede.cpt("Flw", True)[()]["t"], Fraction("0.2"))
        self.assertEqual(rede.cpt("B", True)[()]["t"], Fraction("0.9"))
        self.assertEqual(rede.cpt("K", True)[()]["t"], Fraction("0.85"))

    def test_cpt_r(self):
        tab = rede.cpt("R", True)
        for chave, p in OFICIAL_R.items():
            self.assertEqual(tab[chave]["t"], Fraction(p), chave)

    def test_cpt_v_nao_invertida(self):
        tab = rede.cpt("V", True)
        self.assertEqual(tab[("t",)]["t"], Fraction("0.05"))   # R=t
        self.assertEqual(tab[("t",)]["f"], Fraction("0.95"))
        self.assertEqual(tab[("f",)]["t"], Fraction("0.9"))    # R=f
        self.assertEqual(tab[("f",)]["f"], Fraction("0.1"))

    def test_cpt_li_ordem_oficial_v_b_k(self):
        tab = rede.cpt("Li", True)
        for chave, p in OFICIAL_LI.items():
            self.assertEqual(tab[chave]["t"], Fraction(p), chave)
            self.assertEqual(tab[chave]["f"], 1 - Fraction(p), chave)

    def test_ordem_trocada_seria_detectada(self):
        """Se as colunas (V,B,K) fossem lidas como (B,V,K), as linhas
        (t,f,t) e (f,t,t) trocariam de valor; aqui exigimos os valores certos."""
        tab = rede.cpt("Li", True)
        self.assertNotEqual(tab[("t", "f", "t")]["t"], tab[("f", "t", "t")]["t"])
        self.assertEqual(tab[("f", "t", "t")]["t"], Fraction("0.3"))
        self.assertEqual(tab[("t", "f", "t")]["t"], Fraction("0.01"))

    def test_layout_matriz_pgmpy(self):
        """Coluna j da matriz corresponde à j-ésima combinação (1º pai = mais lento)."""
        m = rede.matriz_valores("Li", True)
        self.assertEqual(len(m), 2)
        self.assertEqual(len(m[0]), 8)
        # índice = idx(V)*4 + idx(B)*2 + idx(K), com t=0 e f=1
        self.assertEqual(m[0][0], Fraction("0.99"))    # (t,t,t)
        self.assertEqual(m[0][3], Fraction("0.001"))   # (t,f,f)
        self.assertEqual(m[0][4], Fraction("0.3"))     # (f,t,t)
        self.assertEqual(m[0][7], 0)                   # (f,f,f)
        self.assertEqual(m[1][7], 1)
        r = rede.matriz_valores("R", True)
        # índice = idx(Str)*2 + idx(Flw); Flw: t=0, f=1
        self.assertEqual(r[0][0], Fraction("0.6"))     # (dry, t)
        self.assertEqual(r[0][1], Fraction("0.02"))    # (dry, f)
        self.assertEqual(r[0][5], Fraction("0.3"))     # (snow_covered, f)
        v = rede.matriz_valores("V", True)
        self.assertEqual(v[0], [Fraction("0.05"), Fraction("0.9")])


class TestInferenciaManual(unittest.TestCase):
    def test_referencia_snow_covered_exata(self):
        r = im.p_r_dado_str("snow_covered", exato=True)
        self.assertEqual(r["t"], Fraction("0.42"))
        self.assertEqual(r["f"], Fraction("0.58"))
        v = im.p_v_dado_str("snow_covered", exato=True)
        self.assertEqual(v["t"], Fraction("0.543"))
        self.assertEqual(v["f"], Fraction("0.457"))

    def test_referencia_snow_covered_float(self):
        v = im.p_v_dado_str("snow_covered")
        self.assertAlmostEqual(v["t"], 0.543, places=12)
        self.assertAlmostEqual(v["f"], 0.457, places=12)

    def test_enumeracao_concorda_com_formula(self):
        for s in rede.ESTADOS["Str"]:
            a = im.p_v_dado_str(s, exato=True)
            b = im.consulta("V", {"Str": s}, exato=True)
            self.assertEqual(a, b, s)

    def test_outras_ruas(self):
        self.assertEqual(im.p_v_dado_str("dry", True)["t"], Fraction("0.7844"))
        self.assertEqual(im.p_v_dado_str("wet", True)["t"], Fraction("0.7045"))

    def test_conjunta_soma_um(self):
        total = sum(im.probabilidade_conjunta(a, exato=True) for a in im.todas_atribuicoes())
        self.assertEqual(total, 1)
        self.assertEqual(sum(1 for _ in im.todas_atribuicoes()), 192)

    def test_independencias_do_enunciado(self):
        for x, y in [("Str", "Flw"), ("Str", "B"), ("Str", "K"), ("Flw", "B"),
                     ("Flw", "K"), ("B", "K"), ("R", "B"), ("R", "K"),
                     ("V", "B"), ("V", "K")]:
            self.assertEqual(im.max_diferenca_independencia(x, y, exato=True), 0, (x, y))
        self.assertEqual(im.max_diferenca_independencia("Li", "R", ("V",), True), 0)
        self.assertEqual(im.max_diferenca_independencia("V", "Str", ("R",), True), 0)
        self.assertEqual(im.max_diferenca_independencia("V", "Flw", ("R",), True), 0)

    def test_questao_d_str_li(self):
        self.assertEqual(im.max_diferenca_independencia("Li", "Str", ("V",), True), 0)
        self.assertEqual(im.max_diferenca_independencia("Li", "Str", ("V", "R"), True), 0)
        # sem condicionar existe dependência (via R e V): não há contradição
        self.assertGreater(im.max_diferenca_independencia("Li", "Str"), 0.05)

    def test_evidencia_impossivel(self):
        # Li=t com V=f, B=f, K=f tem probabilidade 0
        with self.assertRaises(ValueError):
            im.consulta("Str", {"Li": "t", "V": "f", "B": "f", "K": "f"})


@unittest.skipUnless(PGMPY_OK, "pgmpy não está instalado neste ambiente")
class TestPgmpy(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.modelo = rede.construir_rede()

    def test_check_model_e_estrutura(self):
        self.assertTrue(self.modelo.check_model())
        self.assertEqual(set(self.modelo.edges()), set(rede.ARESTAS))
        self.assertEqual(set(self.modelo.nodes()), set(rede.ESTADOS))
        self.assertNotIn(("Str", "Li"), set(self.modelo.edges()))

    def test_cpds_batem_com_tabelas_oficiais(self):
        import numpy as np
        for var in rede.ORDEM_TOPOLOGICA:
            cpd = self.modelo.get_cpds(var)
            self.assertEqual(list(cpd.variables), [var] + list(rede.PAIS[var]), var)
            for pais, dist in rede.cpt(var).items():
                for estado, p in dist.items():
                    idx = [cpd.state_names[var].index(estado)]
                    for nome, val in zip(rede.PAIS[var], pais):
                        idx.append(cpd.state_names[nome].index(val))
                    self.assertAlmostEqual(float(np.asarray(cpd.values)[tuple(idx)]), p, 12,
                                           (var, pais, estado))

    def test_pgmpy_igual_ao_manual(self):
        from pgmpy.inference import VariableElimination
        ve = VariableElimination(self.modelo)
        casos = [("V", {"Str": s}) for s in rede.ESTADOS["Str"]] + [
            ("R", {"Li": "f"}), ("V", {"Li": "t"}), ("Flw", {"Li": "f", "Str": "wet"}),
            ("Str", {"Li": "f", "B": "t", "K": "t"}), ("Li", {})]
        for var, ev in casos:
            q = ve.query([var], evidence=ev, show_progress=False)
            pg = dict(zip(q.state_names[var], [float(x) for x in q.values]))
            man = im.consulta(var, ev)
            for k in man:
                self.assertAlmostEqual(pg[k], man[k], 9, (var, ev, k))

    def test_referencia_0_543_no_pgmpy(self):
        from pgmpy.inference import VariableElimination
        q = VariableElimination(self.modelo).query(["V"], evidence={"Str": "snow_covered"},
                                                   show_progress=False)
        pg = dict(zip(q.state_names["V"], [float(x) for x in q.values]))
        self.assertAlmostEqual(pg["t"], 0.543, 9)
        self.assertAlmostEqual(pg["f"], 0.457, 9)


if __name__ == "__main__":
    unittest.main(verbosity=2)
