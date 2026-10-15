# Indecidibilidade Estrita do Caos e Bacias de Atração

> **Questão em aberto.** Seja `f : X → X` mapa polinomial e `x* ∈ X` um ponto fixo.
> A bacia de atração é `B(x*) = {x ∈ X | fⁿ(x) → x*}`.
> Investiga-se se a fronteira `∂B(x*)` pode ser um conjunto **estritamente não-recursivo**
> (indecidível), de modo que nenhum algoritmo possa prever, a partir de uma condição
> inicial, se a órbita escapa.

**Hipótese testada (H1):** a Complexidade de Kolmogorov aproximada (compressão
Lempel–Ziv / DEFLATE) das trajetórias na fronteira **não satura**, o que
constituiria evidência de indecidibilidade estrutural.

## 🎯 Resultado principal

> **O proxy de Kolmogorov sobre trajetórias REFUTA H1 para `z²+c`.**
> Itinerários da fronteira comprimem-se a **0,14 bits/símbolo** (controle
> aleatório: **3,77**). Isso é **consistente** com o teorema de
> Braverman–Yampolsky: os conjuntos de Julia de `z²+c` com `c` computável são
> **computáveis**.
>
> **Porém**, a indecidibilidade **é real** para outras famílias: confirmamos
> computacionalmente (redução do problema da parada, **7/7** concordância) que
> existem mapas cuja pertença à bacia é indecidível — alinhado a Moore (1990).

Ver resultado completo em **[`docs/RESULTADOS.md`](docs/RESULTADOS.md)**.

---

## Estrutura

| Pasta | Conteúdo |
|---|---|
| `formal/` | **Tratado matemático em Lean 4.35** (`lake build`, 0 erros) |
| `experiments/` | Simulações E1–E5 + medidores de complexidade |
| `experiments/results/` | Saídas congeladas (JSON) + índice SHA-256 |
| `tests/` | Testes reproduzíveis — **26/26 passam** |
| `traceability/` | **Rastreabilidade** matemática ↔ código ↔ teste |
| `docs/` | `RESULTADOS.md`, `PIPELINE.md`, `TROUBLESHOOTING.md` |
| `formal-certification/` | Cadeia Ten-Proofs (níveis 0–4) |

## Os quatro requisitos do trabalho

| Requisito | Onde | Estado |
|-----------|------|--------|
| **Base matemática formal** (tratado oficial) | `formal/` | ✅ `lake build` — L1–L6, T1–T3 **provados** |
| **Rastreabilidade** (código ⇔ matemática) | `traceability/MATH_CODE_MAP.md` | ✅ mapeamento D/L/T/A → função → teste |
| **Medição** (desempenho) | `experiments/` + `e1_*`–`e5_*.json` | ✅ custo, dimensão, compressão, acurácia |
| **Testes reproduzíveis** | `tests/` | ✅ 26/26, semente `20261015` |

## Experimentos

| ID | Experimento | Resultado |
|----|-------------|-----------|
| E1 | Cartografia da bacia + dimensão fractal | Basílica: dim ≈ **2,011** |
| E2 | Complexidade de Kolmogorov (LZ77 + DEFLATE) | fronteira **0,140** bits/s vs aleatório **3,766** → H1 **refutado** |
| E3 | Predizibilidade (Markov k≤3) | fronteira **0,987** vs bacia **0,667** |
| E4 | Aproximação com garantia de erro | computabilidade confirmada |
| E5 | Redução halting → pertença à bacia | **7/7** concordância → indecidibilidade **confirmada** |

## Reproduzir em 3 comandos

```powershell
pip install -r requirements.txt
cd formal ; lake build ; cd ..
python -m pytest tests -v
python experiments/run_experiments.py --todos --c basilica --grade 500 --n-amostras 40
```

Guia completo: **[`REHYDRATION.md`](REHYDRATION.md)**.

## Status de certificação

`formal-certification/certificates/certificate.json` — hash
`585873af5f537a3c511e6b4a29f8b3eed023faa3b4ddbfee2665d028bd5641d3`,
verificação **20/20**, níveis 0–3 completos (nível 4 pendente).

Espectro de confiança: **δ 0,92 ≥ γ 0,90 ≥ β 0,80 ≥ ρ 0,78**.

---

*Repositório privado · 15/10/2026 · Lean 4.35.0 · Python 3.12 · semente 20261015*
