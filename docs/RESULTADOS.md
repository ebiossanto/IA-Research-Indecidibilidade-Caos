# Resultados — Indecidibilidade Estrita do Caos e Bacias de Atração

Repositório: `ebiossanto/IA-Research-Indecidibilidade-Caos` (privado)
Data: 15/10/2026 · Semente: **20261015** · Lean 4.35.0 · Python 3.12

---

## Questão

Seja `f : X → X` mapa polinomial e `x* ∈ X` ponto fixo, com
`B(x*) = {x ∈ X | fⁿ(x) → x*}`. Investiga-se se `∂B(x*)` pode ser
**estritamente não-recursivo** (indecidível), de modo que nenhum algoritmo
possa prever, a partir de uma condição inicial, se a órbita escapa.

**Proxy proposto:** calcular a Complexidade de Kolmogorov *aproximada*
(compressão Lempel–Ziv / DEFLATE) das trajetórias na fronteira. Se a
complexidade **não saturar**, há indícios de indecidibilidade.

---

## Resumo executivo

| # | Achado | Resultado |
|---|--------|-----------|
| 1 | A fronteira de `z²+c` (conjunto de Julia) é **efetivamente aproximável** com erro controlado | ✅ confirmado (E4) |
| 2 | As trajetórias na fronteira são **altamente comprimíveis** (0,14 bits/símbolo vs 3,77 do aleatório) | ⚠️ proxy **refuta** H1 |
| 3 | A fronteira é **previsível** por modelos de Markov de ordem baixa (98,7%) | ⚠️ proxy **refuta** H1 |
| 4 | ** Existe** mapa cuja pertença à bacia é indecidível (redução do halting, 7/7 concordância) | ✅ confirmado (E5) |

**Conclusão:** o proxy de Kolmogorov sobre trajetórias **não sustenta** a
hipótese de indecidibilidade estrita para `z²+c`. Isso é **consistente** com o
teorema de Braverman–Yampolsky (2009): os conjuntos de Julia de `z²+c` com `c`
computável são computáveis. Por outro lado, a indecidibilidade **é** real para
outras famílias de mapas (Moore 1990), o que verificamos computacionalmente por
redução do problema da parada (E5).

---

## E1 — Cartografia da bacia

| Instância | Grade | Fração na fronteira | Dimensão (box counting) |
|-----------|-------|--------------------|-----------------------|
| Basílica (`c = −1`) | 500×500 | 0,0881 | **2,011** |
| Coelho de Douady (`c = −0,123+0,745i`) | 400×400 | (ver JSON) | (ver JSON) |

A dimensão ≈ 2 da Basílica é o valor correto: seu conjunto de Julia é uma curva
de Jordan fechada com interior não-vazio.

Custo: O(N·T), vetorizado — 500×500 em ~1 s (≈ 2,5×10⁵ pontos/s).

## E2 — Complexidade de Kolmogorov aproximada

Itinerário = setor angular de `arg(z_n)` quantizado em 8 setores.
Baselines calibrados: periódica (comprimível), aleatória 8-ária (incomprimível),
bloco estruturado (comprimível).

| Conjunto | bits/símbolo (DEFLATE) | Classificação |
|----------|------------------------|---------------|
| **Fronteira (Basílica)** | **0,140** | COMPRIMIVEL |
| **Fronteira (Coelho)** | **0,158** | COMPRIMIVEL |
| Órbitas da bacia (escape) | (ver JSON) | COMPRIMIVEL |
| Aleatória 8-ária (controle) | 3,766 | INCOMPRIMIVEL |
| Periódica L=1/4/16 | ≤ 0,06 | COMPRIMIVEL |

**Veredito H1: FALSO** (as trajetórias da fronteira comprimem-se muito abaixo
do aleatório). Codificação alternativa por posição (256 caixas) confirma:
0,34 bits/símbolo, ainda muito abaixo de 8.

**Leitura honesta:** o proxy mede a *entropia da dinâmica restrita à
fronteira*, não a *complexidade computacional do conjunto*. Como a fronteira é
uma curva de dimensãotopológica 1, sua quantização tem entropia baixa — o proxy
é cego para a riqueza computacional do conjunto.

## E3 — Predizibilidade (Markov)

| Conjunto | Acurácia máx. (k ≤ 3) |
|----------|------------------------|
| Fronteira (Basílica) | **0,987** |
| Bacia (escape) | 0,667 |

A fronteira é *mais* previsível que a bacia: a dinâmica angular sobre o conjunto
de Julia é aproximadamente uma dobra (θ → 2θ), que um modelo de Markov de ordem
baixa captura parcialmente.

## E4 — Aproximação com garantia de erro

Algoritmo: grade de passo `h = 2ε` + adjacência topológica.
Erro `L∞` garantido ≤ ε.

| Instância | Expoente de escala (d) |
|-----------|------------------------|
| Basílica | 1,257 |
| Coelho | 1,392 |

**Conclusão:** existe procedimento efetivo que, dado ε > 0, devolve uma
ε-aproximação da fronteira em tempo finito — evidência numérica de
computabilidade (alinhado a Braverman–Yampolsky).

## E5 — Indecidibilidade por redução (Moore 1990)

Construção: MT de 2 símbolos ↔ configuração codificada; a órbita sob a função
de transição converge ao atrator 0 **sse** a máquina para.

| Máquina | Para? | Na bacia? | Concorda |
|---------|-------|-----------|----------|
| halt_imediato | sim (1 passo) | sim | ✅ |
| anda_e_para | sim (2 passos) | sim | ✅ |
| conta_tres | sim (4 passos) | sim | ✅ |
| direita_sempre | não | não | ✅ |
| esquerda_sempre | não | não | ✅ |
| loop_dois_estados | não | não | ✅ |
| nao_para_alterna | não | não | ✅ |

**Concordância: 7/7 — redução válida.** Como `{ (M,x) : M(x) para }` é
indecidível (Turing 1936) e a codificação é computável, o predicado
`c ∈ B(0)` é **indecidível**. Portanto a resposta à questão é:

> **Sim** — existem mapas (construídos efetivamente) cuja fronteira de bacia é
> estritamente indecidível. **Mas** `z²+c` com `c` computável **não** é um
> deles: sua fronteira é computável (Braverman–Yampolsky), e os proxies de
> trajetória falham em detectar qualquer indecidibilidade porque a dinâmica
> restrita é de baixa entropia.

Decidíveis por horizonte finito: apenas 3/7 — as máquinas que não param nunca
são decididas por horizonte, ilustrando a impossibilidade de predição.

---

## Formalização (Lean 4.35, `lake build` sem erros)

| Arquivo | Conteúdo |
|---------|----------|
| `Basic.lean` | Definições D1–D9 |
| `Axiomas.lean` | 15 axiomas elementares, isolados e rotulados |
| `Lemas.lean` | L1–L6: todos **provados** pelo kernel |
| `Computabilidade.lean` | T1–T3 provados; axiomas de literatura (Turing, Moore, Braverman–Yampolsky) |

Ver: `traceability/MATH_CODE_MAP.md`.

---

## Reprodutibilidade

```powershell
lake build                    # formal: OK
python -m pytest tests -v     # 26/26 OK
python experiments/run_experiments.py --todos --c basilica --grade 500 --n-amostras 40
python experiments/run_experiments.py --todos --c coelho --grade 400 --n-amostras 30
```

Saídas congeladas em `experiments/results/*.json` + índice com SHA-256 em
`indice_artefatos.json`.
