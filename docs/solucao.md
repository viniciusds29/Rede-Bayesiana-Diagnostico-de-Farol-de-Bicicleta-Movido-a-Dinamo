# Solução da 1ª Questão

Disciplina: Inteligência Artificial — 2º Trabalho (UFAM/IComp, Prof. Edjard Mota, turmas E500 & CB01).

## (a) Rede bayesiana

```
 Str ──┐
       ├──▶ R ──▶ V ──┐
 Flw ──┘              ├──▶ Li
              B ──────┤
              K ──────┘
```

Arestas: Str→R, Flw→R, R→V, V→Li, B→Li, K→Li.

Figura com a CPT de cada nó (letras (a) e (b)):

![Rede bayesiana com as CPTs](rede_com_cpts.png)

Justificativa a partir das independências do enunciado:

- Str, Flw, B e K são independentes aos pares → não há arestas entre eles; são nós raiz.
- R é causada pela rua (Str) e pelo desgaste do volante (Flw) → pais de R = {Str, Flw}.
- P(V | R, Str) = P(V | R) e P(V | R, Flw) = P(V | R) → o único pai de V é R.
- P(Li | V, R) = P(Li | V) e a tabela dada depende de (V, B, K) → pais de Li = {V, B, K}.
- (R, B), (R, K), (V, B), (V, K) independentes → B e K não influenciam R nem V.

## (b) e (c) CPTs

A tabela de Li é a fornecida no enunciado (ordem V, B, K). Os demais valores foram escolhidos de forma plausível
(letra c). Todas as tabelas estão em `docs/cpts.md`.

## (d) Não há aresta (Str, Li)

Argumento (d-separação e fatoração). Pela fatoração da rede, P(Li | todas as outras variáveis) = P(Li | V, B, K): o único pai de Li que depende de Str é V, e Str não é pai de Li. Em consequência, como B e K são nós raiz (independentes de V e de Str),

P(Li | V, Str) = Σ_{B,K} P(Li | V, B, K) · P(B) · P(K),

expressão que **não depende de Str**. Logo Li ⊥ Str | V: conhecer a rua não acrescenta informação sobre a luz quando se conhece V. Em termos de d-separação, o único caminho entre Str e Li é a cadeia Str→R→V→Li, bloqueada por V (e por R). Como a dependência é inteiramente mediada por R e V, uma aresta direta Str→Li seria redundante e não faz parte da rede. (Sem condicionar em V a dependência existe: a cadeia está aberta; ausência de aresta não é independência marginal.)

Verificação numérica (execução real, `results/output.txt`): a maior diferença |P(Li | Str, V) − P(Li | V)| sobre todos os
valores é da ordem de 1e-16 (erro de arredondamento), e nos testes com frações exatas é exatamente 0. Sem condicionar em V,
existe dependência (diferença máxima 0,0895), como esperado para uma cadeia causal.

## (e) P(V | Str = snow_covered)

Passo 1 — marginalizar Flw (Str ⊥ Flw):

P(R=t | snow_covered) = P(R=t | snow, Flw=t)·P(Flw=t) + P(R=t | snow, Flw=f)·P(Flw=f) = 0,90·0,20 + 0,30·0,80 = 0,18 + 0,24 = **0,42**

P(R=f | snow_covered) = 0,58.

Passo 2 — marginalizar R (usando P(V | R, Str) = P(V | R)):

P(V=t | snow_covered) = P(V=t | R=t)·0,42 + P(V=t | R=f)·0,58 = 0,05·0,42 + 0,90·0,58 = 0,021 + 0,522 = **0,543**

P(V=f | snow_covered) = 0,95·0,42 + 0,10·0,58 = 0,399 + 0,058 = **0,457**

Resultados para as demais ruas (calculados pelo programa): P(V=t | dry) = 0,7844; P(V=t | wet) = 0,7045.
Na neve o dínamo escorrega mais e, por isso, gera tensão com menos frequência.
