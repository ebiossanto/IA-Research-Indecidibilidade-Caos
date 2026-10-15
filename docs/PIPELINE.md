# Pipeline — Descoberta → Formalização → Verificação → Certificação → Reprodutibilidade

## 1. Descoberta

* Leitura da questão e dos controles teóricos conhecidos
  (computabilidade de conjuntos de Julia — Braverman–Yampolsky 2009;
  indecidibilidade em sistemas dinâmicos — Moore 1990).
* Escolha do sistema experimental: `f(z) = z² + c` (estritamente polinomial),
  com duas instâncias: **Basílica** (`c = −1`) e **Coelho de Douady**
  (`c = −0,123 + 0,745i`).
* Definição do proxy: compressão LZ77 com janela W + DEFLATE (bits/símbolo),
  com baselines periódica / aleatória / estruturada.

## 2. Formalização

* `formal/ChaosBasins/Basic.lean` — definições (iterada, convergência, bacia,
  bacia do infinito, ponto fixo, atrator, fronteira sequencial, mapas).
* `formal/ChaosBasins/Lemas.lean` — L1–L6 provados.
* `formal/ChaosBasins/Computabilidade.lean` — T1–T3 provados + axiomas de
  literatura isolados.
* `formal/ChaosBasins/Axiomas.lean` — 15 axiomas elementares, explícitos.

Build: `cd formal && lake build`.

## 3. Verificação

| Verificação | Comando | Resultado |
|-------------|---------|-----------|
| Kernel Lean | `lake build` | ✅ 7 jobs |
| Testes | `python -m pytest tests -v` | ✅ 26/26 |
| Experimentos | `python experiments/run_experiments.py --todos` | ✅ 5 experimentos |
| Certificado | `certifier_core.py verificar` | ✅ 20/20 |

Saídas congeladas em `formal-certification/results/` com SHA-256.

## 4. Certificação

`formal-certification/certificates/certificate.json`
(hash `585873af…`, níveis 0–3 completos, nível 4 pendente).

## 5. Reprodutibilidade

* Semente fixa `SEED = 20261015` em todo o código.
* Sem rede, sem ferramentas externas (núcleo puro do Lean 4 + stdlib Python +
  numpy).
* Versão congelada: `lean-toolchain = leanprover/lean4:4.35.0`.
* Comando único: `python formal-certification/experiments/congelar_verificacoes.py`.
