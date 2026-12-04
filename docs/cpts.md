# CPTs oficiais

Convenção: estados binários `t`/`f`. As tabelas mostram P(var = t | pais); P(var = f | pais) = 1 − P(var = t | pais).
A ordem das colunas de cada tabela é a **ordem oficial do enunciado** e é a mesma usada em `src/rede.py`.

## Variáveis e estados

| Variável | Significado | Estados |
|---|---|---|
| Str | Condição da rua | dry, wet, snow_covered |
| Flw | Volante do dínamo desgastado | t, f |
| R | Dínamo deslizando | t, f |
| V | Dínamo mostra tensão | t, f |
| B | Lâmpada ok | t, f |
| K | Cabo ok | t, f |
| Li | Luz ligada | t, f |

## Distribuições a priori

| Str | P(Str) |
|---|---:|
| dry | 0,50 |
| wet | 0,30 |
| snow_covered | 0,20 |

| Variável | P(= t) | P(= f) |
|---|---:|---:|
| Flw | 0,20 | 0,80 |
| B | 0,90 | 0,10 |
| K | 0,85 | 0,15 |

## P(R | Str, Flw)

| Str | Flw | P(R=t) | P(R=f) |
|---|---|---:|---:|
| dry | f | 0,02 | 0,98 |
| dry | t | 0,60 | 0,40 |
| wet | f | 0,10 | 0,90 |
| wet | t | 0,75 | 0,25 |
| snow_covered | f | 0,30 | 0,70 |
| snow_covered | t | 0,90 | 0,10 |

## P(V | R)

| R | P(V=t) | P(V=f) |
|---|---:|---:|
| t | 0,05 | 0,95 |
| f | 0,90 | 0,10 |

Interpretação: se o dínamo está escorregando (R=t), quase nunca gera tensão; se não está (R=f), gera tensão em 90 % dos casos.

## P(Li | V, B, K)  — colunas na ordem (V, B, K)

| V | B | K | P(Li=t) | P(Li=f) |
|---|---|---|---:|---:|
| t | t | t | 0,99 | 0,01 |
| t | t | f | 0,01 | 0,99 |
| t | f | t | 0,01 | 0,99 |
| t | f | f | 0,001 | 0,999 |
| f | t | t | 0,30 | 0,70 |
| f | t | f | 0,005 | 0,995 |
| f | f | t | 0,005 | 0,995 |
| f | f | f | 0 | 1 |

## Verificações automáticas

- Toda coluna de toda CPT soma 1 (teste exato com `fractions.Fraction` e teste com `float`).
- Os valores acima são conferidos nos testes por uma cópia independente digitada em `tests/test_rede.py`.
- Há testes que falham se a CPT de V for invertida ou se Li for lida na ordem (B, V, K).
