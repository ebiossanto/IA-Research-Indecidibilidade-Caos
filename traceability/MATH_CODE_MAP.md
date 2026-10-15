# Rastreabilidade: Matemática ↔ Código ↔ Testes

> Regra: **cada** afirmação matemática do tratado (`formal/`) tem um teste
> correspondente. Se um teste muda de resultado, a afirmação correspondente
> deve ser revisitada.

Lenda: **D** = definição, **L** = lema, **T** = teorema, **A** = axioma.

---

## 1. Definições (`formal/ChaosBasins/Basic.lean`)

| ID | Objeto matemático | Símbolo Lean | Código | Teste |
|----|-------------------|--------------|--------|------|
| D1 | Iterada de um mapa | `iterate` | `julia_lab.classificar_grade` (loop de iteração) | `T2.*` |
| D2 | Convergência ao ponto fixo | `converge` | `chaos_maps.CubicUnimodal.coletar_itinerario` (critério ε, k) | `T2.*` |
| D3 | Bacia de atração | `bacia` | `julia_lab` classes `FRONTEIRA`/`BACIA` | `T2.*` |
| D4 | Bacia do infinito | `baciaInfinito` | `julia_lab.itinerario_angular` (`ESCAPE`) | `T2.test_fora_do_disco_escapa` |
| D5 | Ponto fixo / atrator | `pontoFixo` / `atrator` | `chaos_maps.CubicUnimodal.eh_ponto_fixo` | `T2.*` |
| D6 | Fronteira sequencial | `naFronteira` | `julia_lab.fronteira_por_adjacencia` + `teste_escape_condicional` | `T2.*` |
| D7 | Fronteira da bacia do ∞ | `fronteiraBaciaInfinito` | `julia_lab.amostrar_fronteira_refinada` | `T3.*` |
| D8 | Mapa quadrático | `quadratico` | `julia_lab.JuliaZ2C` (`z*z + c`) | `T2.*` |
| D9 | Mapa cúbico unimodal | `cubico` | `chaos_maps.CubicUnimodal` | — |

## 2. Axiomas (`formal/ChaosBasins/Axiomas.lean`) — fatos NÃO derivados aqui

| ID | Enunciado | Por que é axioma | Verificação pretendida |
|----|-----------|------------------|------------------------| 
| A1 | `abs_add_le` (triangular) | sem `linarith`/Mathlib no ambiente | Mathlib + `lake build` |
| A2 | `abs_mul` | idem | idem |
| A3 | `abs_neg` | idem | idem |
| A4 | `quad_expande` (`\|c\|≤1, 2≤\|x\| ⇒ (3/2)\|x\| ≤ \|x²+c\|`) | desigualdade real elementar | idem |
| A5 | `pow_sem_limite` | ilimitude de `(3/2)ⁿ` | idem |
| A6 | `arquimediano` | propriedade arquimediana | idem |
| A7 | `mul_le_mul_right` | monotonia do produto | idem |
| A8 | `mul_swap` | comutação parcial | idem |
| A9–A15 | `tres_meios_pos`, `pow_ge_one`, `lt_of_lt_of_le`, `le_lt_trans`, `um_le_dois`, `abs_zero`, `pow_nonneg` | rotina | idem |

## 3. Lemas e teoremas (`formal/ChaosBasins/Lemas.lean`) — **provados**

| ID | Enunciado | Código | Teste |
|----|-----------|--------|------|
| L1 | `iterate_ponto_fixo`: ponto fixo é invariante | `chaos_maps` fixo | `T2.test_ponto_critico_nao_escapa` |
| L1b | `iterate_shift`: iterada comuta com `f` | loops | — |
| L2 | `ponto_fixo_na_bacia`: fixo está na bacia | — | — |
| L3 | `bacia_invariante`: bacia é invariante | — | — |
| L4 | `atrator_contem_ponto` | — | — |
| L5 | `iterate_abs_cresce`: `(3/2)ⁿ\|x₀\| ≤ \|fⁿ(x₀)\|` | `julia_lab` (escape em grade) | `T2.test_fora_do_disco_escapa` |
| L6 | `escape_quadratico`: disco exterior escapa | `julia_lab.classificar_grade` | `T2.test_fora_do_disco_escapa` |

## 4. Computabilidade (`formal/ChaosBasins/Computabilidade.lean`)

| ID | Enunciado | Tipo | Código | Teste |
|----|-----------|------|--------|------|
| — | `decididoPor`, `indecidivel` | definição | `reducao_mt` | `T4.*` |
| A-T | `turing_parada_indecidivel` | **axioma** (Turing 1936) | — | — |
| A-M | `moore_indecidivel_bacias` | **axioma** (Moore 1990) | `reducao_mt` | `T4.test_concordancia_total` |
| A-BY | `braverman_yampolsky_julia_computavel` | **axioma** (B&Y 2009) | `run_experiments.e4_aproximacao` | `T2.*` |
| T1 | `indecidivel_por_reducao_turing` | **teorema provado** | `reducao_mt.e5_reducao` | `T4.test_concordancia_total` |
| T2 | `decididor_do_complementar` | **teorema provado** | — | — |
| T3 | `disco2_sub_bacia_infinito` | **teorema provado** (corolário de L6) | `julia_lab` | `T2.test_fora_do_disco_escapa` |

## 5. Métricas e experimentos

| Métrica | Fonte matemática | Código | Resultado |
|---------|------------------|--------|-----------|
| Dimensão fractal (box counting) | `naFronteira` | `julia_lab.dimensao_box_counting` | `e1_*.json` |
| Taxa LZ77 `c_n/n` | proxy de `K(s)/n` | `lz_complexity.lz77` | `e2_*.json` |
| Bits/símbolo (DEFLATE) | proxy de `K(s)/n` | `lz_complexity.bits_por_simbolo` | `e2_*.json` |
| Saturação | comportamento assintótico | `lz_complexity.detectar_saturacao` | `e2_*.json` |
| Acurácia de Markov | previsibilidade | `run_experiments.e3_predizibilidade` | `e3_*.json` |
| Apromixação com garantia | computabilidade | `run_experiments.e4_aproximacao` | `e4_*.json` |
| Redução halting→bacia | indecidibilidade | `reducao_mt.e5_reducao` | `e5_*.json` |

---

## Verificação de máquina (comandos exatos)

```powershell
# 1. Formal: kernel Lean 4.35
cd formal
lake build

# 2. Testes reproduzíveis
python -m pytest tests -v

# 3. Experimentos (gera JSON + índice SHA-256)
python experiments/run_experiments.py --todos --c basilica --grade 500 --n-amostras 40
python experiments/run_experiments.py --todos --c coelho  --grade 400 --n-amostras 30
```

> **Nota de honestidade.** Os axiomas A1–A15 e A-T/A-M/A-BY **não** são
> verificados pelo kernel deste tratado; eles são fatos de literatura ou
> aritmética elementar. Os teoremas T1, T2, T3 e L1–L6 **são** verificados pelo
> kernel (build acima sem erros).
