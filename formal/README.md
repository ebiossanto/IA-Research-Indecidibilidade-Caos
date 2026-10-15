# Tratado formal — Indecidibilidade do Caos e Bacias de Atração

Base matemática em **Lean 4.35** (núcleo puro, sem Mathlib — `lake build` é
autossuficiente e verificável em qualquer máquina).

## Módulos

| Arquivo | Conteúdo |
|---------|----------|
| `ChaosBasins/Basic.lean` | Definições: iterada, convergência, bacia, bacia do infinito, ponto fixo, atrator, fronteira sequencial, mapas quadrático e cúbico |
| `ChaosBasins/Axiomas.lean` | 15 fatos aritméticos elementares, declarados como `axiom` e **isolados** |
| `ChaosBasins/Lemas.lean` | **L1–L6 provados**: invariância do ponto fixo, pertença à bacia, invariância da bacia, crescimento geométrico `(3/2)ⁿ·|x₀| ≤ |fⁿ(x₀)|`, teorema de escape |
| `ChaosBasins/Computabilidade.lean` | **T1–T3 provados**: transferência de indecidibilidade por redução, complementar de decidível, disco exterior na bacia. Axiomas de literatura (Turing 1936, Moore 1990, Braverman–Yampolsky 2009) |
| `Raiz.lean` | importa todos os módulos |

## Compilar

```powershell
cd formal
lake build
```

Saída esperada: `Build completed successfully (7 jobs).`

## Por que axiomas?

O ambiente não possui Mathlib; sem `linarith`/`nlinarith`/`ring` sobre `Rat`,
desigualdades reais elementares exigiriam dezenas de linhas cada. Optamos por
**declará-las explicitamente** (`axiom`) em `Axiomas.lean`, de modo que o
leitor saiba exatamente quais afirmações **não** foram verificadas pelo kernel.
Verificá-las com Mathlib é o próximo passo registrado na cadeia de certificação.

## Rastreabilidade

Cada definição/lema/teorema está mapeado para código e teste em
`../traceability/MATH_CODE_MAP.md`.
