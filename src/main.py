"""Executa o Trabalho B: monta a rede, responde às questões (a)-(e) e grava
results/output.txt a partir da execução real.

Uso (a partir da raiz do projeto):
    python -m src.main
"""
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
if str(RAIZ) not in sys.path:          # permite também `python src/main.py`
    sys.path.insert(0, str(RAIZ))

from src import inferencia_manual as im          # noqa: E402
from src.rede import (ARESTAS, ESTADOS, ORDEM_TOPOLOGICA, PAIS, cpt,   # noqa: E402
                      construir_rede, pgmpy_disponivel, validar_cpts)

SAIDA = RAIZ / "results" / "output.txt"
TOL = 1e-9


def main():
    linhas = []

    def log(texto=""):
        print(texto)
        linhas.append(str(texto))

    def fmt(dist):
        return ", ".join(f"{k}={v:.6f}" for k, v in dist.items())

    log("=" * 68)
    log("REDE BAYESIANA - FAROL DE BICICLETA COM DINAMO (Trabalho B)")
    log("=" * 68)

    # (a) estrutura ---------------------------------------------------------
    log("\n[a] Estrutura da rede")
    for a, b in ARESTAS:
        log(f"    {a} -> {b}")
    for var in ORDEM_TOPOLOGICA:
        pais = PAIS[var]
        log(f"    pais({var}) = {pais if pais else '{}'}")

    # (b)/(c) CPTs ----------------------------------------------------------
    log("\n[b/c] CPTs (P(var=t | pais); P(var=f) = complemento)")
    validar_cpts()
    log("    Todas as colunas de todas as CPTs somam 1: OK")
    for var in ORDEM_TOPOLOGICA:
        log(f"    {var}  (pais, na ordem: {PAIS[var] or '-'})")
        for chave, dist in cpt(var).items():
            log(f"        {chave!s:<28} " + ", ".join(f"{k}={v:g}" for k, v in dist.items()))

    # (d) ausência da aresta (Str, Li) ---------------------------------------
    log("\n[d] Nao ha aresta (Str, Li)")
    log("    pais(Li) = " + str(PAIS["Li"]) + "  -> Str nao e pai de Li")
    d1 = im.max_diferenca_independencia("Li", "Str", ("V",))
    d2 = im.max_diferenca_independencia("Li", "Str", ("V", "R"))
    d3 = im.max_diferenca_independencia("Li", "Str", ())
    log(f"    max|P(Li | Str, V)    - P(Li | V)|    = {d1:.3e}   (Li indep. de Str dado V)")
    log(f"    max|P(Li | Str, V, R) - P(Li | V, R)| = {d2:.3e}   (idem, dado V e R)")
    log(f"    max|P(Li | Str) - P(Li)|              = {d3:.6f}   (sem condicionar ha dependencia,")
    log("      mas ela passa inteira pelo caminho Str -> R -> V -> Li; uma aresta direta seria redundante)")
    assert d1 < TOL and d2 < TOL and d3 > 1e-3

    log("\n    Independencias afirmadas no enunciado (diferenca maxima, deve ser ~0):")
    pares = [("Str", "Flw"), ("Str", "B"), ("Str", "K"), ("Flw", "B"),
             ("Flw", "K"), ("B", "K"), ("R", "B"), ("R", "K"), ("V", "B"), ("V", "K")]
    for x, y in pares:
        dif = im.max_diferenca_independencia(x, y)
        log(f"      {x:>3} indep. {y:<3}: {dif:.3e}")
        assert dif < TOL
    for x, y, z in [("Li", "R", ("V",)), ("V", "Str", ("R",)), ("V", "Flw", ("R",))]:
        dif = im.max_diferenca_independencia(x, y, z)
        log(f"      P({x} | {y}, {','.join(z)}) = P({x} | {','.join(z)}): {dif:.3e}")
        assert dif < TOL

    # (e) P(V | Str) ---------------------------------------------------------
    log("\n[e] P(V | Str)  -  calculo manual (marginalizando Flw e depois R)")
    for s in ESTADOS["Str"]:
        pr = im.p_r_dado_str(s)
        pv = im.p_v_dado_str(s)
        enum = im.consulta("V", {"Str": s})
        exato = im.p_v_dado_str(s, exato=True)
        log(f"    Str={s:<13} P(R|Str): {fmt(pr)}")
        log(f"    {'':17} P(V|Str): {fmt(pv)}")
        log(f"    {'':17} enumeracao da conjunta: {fmt(enum)}")
        log(f"    {'':17} exato: P(V=t)={exato['t']} = {float(exato['t'])}")
        assert abs(pv["t"] - enum["t"]) < TOL

    pv_neve = im.p_v_dado_str("snow_covered")
    pr_neve = im.p_r_dado_str("snow_covered")
    log("\n    >>> RESULTADO (e) calculado: "
        f"P(V=t | Str=snow_covered) = {pv_neve['t']:.3f},  P(V=f | Str=snow_covered) = {pv_neve['f']:.3f}")
    log(f"        (intermediario: P(R=t | Str=snow_covered) = {pr_neve['t']:.2f})")

    # pgmpy ------------------------------------------------------------------
    log("\n[pgmpy] Comparacao com a inferencia por eliminacao de variaveis")
    if pgmpy_disponivel():
        import pgmpy
        from pgmpy.inference import VariableElimination
        log(f"    pgmpy {getattr(pgmpy, '__version__', '?')}")
        modelo = construir_rede()
        log("    check_model(): OK")
        ve = VariableElimination(modelo)
        consultas = [("V", {"Str": s}) for s in ESTADOS["Str"]] + [
            ("R", {"Li": "f"}), ("V", {"Li": "t"}), ("Str", {"Li": "f", "B": "t", "K": "t"})]
        pior = 0.0
        for var, ev in consultas:
            q = ve.query([var], evidence=ev, show_progress=False)
            p_pg = dict(zip(q.state_names[var], [float(x) for x in q.values]))
            p_man = im.consulta(var, ev)
            dif = max(abs(p_pg[k] - p_man[k]) for k in p_man)
            pior = max(pior, dif)
            log(f"    P({var} | {ev}): pgmpy[{fmt(p_pg)}]  manual[{fmt(p_man)}]  dif={dif:.1e}")
        log(f"    Maior diferenca pgmpy x manual: {pior:.2e}")
        assert pior < 1e-9
    else:
        log("    pgmpy NAO esta instalado neste ambiente: comparacao nao executada.")
        log("    (instale com `pip install -r requirements.txt` e rode novamente)")

    SAIDA.parent.mkdir(exist_ok=True)
    SAIDA.write_text("\n".join(linhas) + "\n", encoding="utf-8")
    print(f"\n[OK] Saida gravada em {SAIDA.relative_to(RAIZ)}")


if __name__ == "__main__":
    main()
