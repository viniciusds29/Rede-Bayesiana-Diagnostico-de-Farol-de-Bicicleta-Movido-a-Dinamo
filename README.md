# Trabalho B — Rede Bayesiana do farol de bicicleta com dínamo

2º Trabalho de Inteligência Artificial (UFAM / IComp)

## Objetivo

Construir a rede bayesiana Str, Flw → R → V → Li ← B, K, inserir as CPTs, mostrar que não há aresta (Str, Li)
e calcular **P(V | Str = snow_covered)**. Resultado: **P(V=t | Str=snow_covered) = 0,543** (P(V=f) = 0,457).

## A rede

```
 Str ──┐
       ├──▶ R ──▶ V ──┐
 Flw ──┘              ├──▶ Li
              B ──────┤
              K ──────┘
```

CPT de Li na ordem oficial das colunas (V, B, K). A rede desenhada com as CPTs está em `docs/rede_com_cpts.png`; as tabelas completas, em `docs/cpts.md`.

## Estrutura

```
trabalho-b/
├── README.md
├── requirements.txt
├── .gitignore
├── PUBLICAR_NO_GITHUB.md
├── gerar_projeto.py        # gera docs/relatorio_completo.pdf e .docx (opcional: reportlab, python-docx)
├── src/
│   ├── __init__.py
│   ├── rede.py             # estados, pais, CPTs e construção da rede pgmpy
│   ├── inferencia_manual.py# inferência sem pgmpy (analítica e por enumeração)
│   └── main.py             # executa tudo e grava results/output.txt
├── tests/
│   ├── __init__.py
│   └── test_rede.py
├── docs/                   # cpts.md, solucao.md, relatorio.md, rede_com_cpts.png (+ relatorio_completo.pdf/.docx)
│   └── gerar_figura.py     # gera rede_com_cpts.png a partir de src/rede.py (opcional, requer matplotlib)
└── results/output.txt
```

## Instalação (ambiente limpo)

Requer Python 3 recente (testado com 3.13; o pgmpy 1.x pede uma versão moderna, consulte a página dele no PyPI).
No macOS/Linux use `python3` para criar o ambiente; depois de ativá-lo, `python` e `pip` funcionam.

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Execução

```bash
python -m src.main
```

Imprime o resultado e regrava `results/output.txt`. A parte manual roda só com a biblioteca padrão; a comparação com o pgmpy
é feita automaticamente quando ele está instalado.

## Testes

```bash
python -m unittest discover -s tests -v     # ou: pytest -v
```

Se o pgmpy não estiver instalado, os 4 testes dele são pulados.

## Principais resultados

| Rua | P(V=t \| Str) |
|---|---:|
| dry | 0,7844 |
| wet | 0,7045 |
| snow_covered | 0,543 |

## Estado da validação

Validado em Python 3.13.5 com pgmpy 1.1.2 e pytest 9.2.0, executando `python -m src.main` e `python -m pytest -v`:
26 testes passando, nenhum pulado. A inferência manual e o pgmpy coincidem (diferença máxima 1,1e-16),
`check_model()` retorna OK e P(V=t | Str=snow_covered) = 0,543.
O FutureWarning sobre `StructureScore` exibido pelo pgmpy 1.1.2 vem da própria biblioteca e não afeta os resultados.



## 📄 Resolução da atividade

A resolução manual das questões (a) a (e), incluindo a representação da rede bayesiana, as tabelas de probabilidades condicionais e os cálculos de inferência, está disponível em:

[**Acessar resolução manuscrita (PDF)**](docs/resolucao-manuscrita.pdf)
