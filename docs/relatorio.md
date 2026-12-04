# Relatório — Rede Bayesiana do Farol de Bicicleta com Dínamo (Trabalho B)

Disciplina: Inteligência Artificial — 2º Trabalho — UFAM/IComp — Prof. Edjard Mota — Entrega individual.

## 1. Objetivo

Modelar com uma rede bayesiana o diagnóstico de um farol de bicicleta movido a dínamo (variáveis Str, Flw, R, V, B, K, Li),
inserir as tabelas de probabilidade condicional e calcular P(V | Str = snow_covered), verificando por computador cada etapa.

## 2. Modelo

Arestas: Str→R, Flw→R, R→V, V→Li, B→Li, K→Li. Os nós Str, Flw, B e K são raízes.
A distribuição conjunta se fatora como:

P(Str, Flw, B, K, R, V, Li) = P(Str) P(Flw) P(B) P(K) P(R | Str, Flw) P(V | R) P(Li | V, B, K)

As CPTs estão em `docs/cpts.md` e desenhadas junto à rede em `docs/rede_com_cpts.png`. A tabela de Li usa a ordem oficial das colunas (V, B, K). Um erro comum é lê-la como
(B, V, K) ou inverter P(V | R); os testes automáticos detectam as duas falhas.

## 3. Metodologia de inferência

1. **Manual analítica** (`p_v_dado_str`): marginaliza Flw e depois R, como na dedução do enunciado.
2. **Manual por enumeração** (`consulta`): soma a conjunta (192 atribuições) e normaliza; serve para qualquer evidência.
3. **pgmpy** (`VariableElimination`): comparação com a biblioteca, quando instalada.

As três usam as mesmas tabelas (`src/rede.py`), mas algoritmos diferentes. Todas as probabilidades são calculadas, nunca digitadas como resultado.
Com `exato=True` as contas usam frações exatas.

## 4. Resultados (execução real, ver `results/output.txt`)

| Rua | P(R=t \| Str) | P(V=t \| Str) | P(V=f \| Str) |
|---|---:|---:|---:|
| dry | 0,136 | 0,7844 | 0,2156 |
| wet | 0,230 | 0,7045 | 0,2955 |
| snow_covered | 0,420 | **0,543** | **0,457** |

Com frações exatas: P(V=t | snow_covered) = 543/1000.

Questão (d): |P(Li | Str, V) − P(Li | V)| ≈ 1e-16 (zero em aritmética exata); sem condicionar em V a diferença máxima é 0,0895.
As independências do enunciado (pares entre Str, Flw, B, K; (R,B), (R,K), (V,B), (V,K); P(Li | V,R) = P(Li | V); P(V | R,Str) = P(V | R); P(V | R,Flw) = P(V | R)) foram todas confirmadas numericamente.

## 5. Interpretação

Na neve, o dínamo escorrega com probabilidade 0,42 (contra 0,136 em rua seca), o que reduz a chance de haver tensão de 0,784 para 0,543.
A luz não depende diretamente da rua: o efeito da rua chega à luz (Li) somente por R e V, por isso não existe aresta Str→Li.

## 6. Testes

`python -m unittest discover -s tests -v` (ou `pytest`) cobre: estrutura e ausência da aresta (Str, Li); normalização exata das CPTs;
valores oficiais de P(Str), P(Flw), P(B), P(K), P(R | Str,Flw), P(V | R) e P(Li | V,B,K); layout das colunas; resultado de referência 0,543 (exato);
independências do enunciado; e, se o pgmpy estiver instalado, `check_model`, conferência das CPDs e igualdade pgmpy × manual.
Também foi verificado que os testes falham quando se introduzem de propósito os dois erros de ordenação descritos na seção 2.
