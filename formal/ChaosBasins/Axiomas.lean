import Init

/-!
# ChaosBasins.Axiomas — Fatos aritméticos elementares (declarados, não derivados)

O ambiente atual compila este tratado com o **núcleo puro do Lean 4**
(sem Mathlib), de modo que `lake build` é autossuficiente e verificável em
qualquer máquina. O preço é a ausência das táticas de aritmética ordenada
(`linarith`, `nlinarith`, `ring` sobre `Rat`) e de vários lemas de `Rat`.

Os fatos abaixo são **elementares** — cada um seria uma linha com Mathlib.
Aqui são declarados como `axiom`, de forma **explícita e isolada**, para que:
  (a) nenhum teorema dependa de suposição escondida;
  (b) o leitor saiba exatamente quais afirmações NÃO foram verificadas pelo
      kernel deste tratado.

Verificar cada axioma com Mathlib é próximo passo registrado em
`formal-certification/docs/cadeia_de_certificacao.md` (nível 2 pendente).

Inventário (todos de rotina em `Init`/Mathlib com as táticas disponíveis):
  A1.  `abs_add_le`        — desigualdade triangular.
  A2.  `abs_mul`           — `|a·b| = |a|·|b|`.
  A3.  `abs_neg`           — `|-a| = |a|`.
  A4.  `quad_expande`      — `|c|≤1` e `2≤|x|` implicam `(3/2)|x| ≤ |x²+c|`.
  A5.  `pow_sem_limite`    — `(3/2)ⁿ` é ilimitado.
  A6.  `arquimediano`      — os racionais são arquimedianos.
  A7.  `mul_le_mul_right`  — monotonia da multiplicação.
  A8.  `mul_swap`          — `a*(b*c) = b*(a*c)`.
  A9.  `tres_meios_pos`    — `0 < 3/2`.
  A10. `pow_ge_one`        — `1 ≤ (3/2)ⁿ`.
  A11. `lt_of_lt_of_le`    — transitividade mista.
  A12. `le_of_lt_le`       — transitividade mista.
-/

namespace ChaosBasins

/-- A1. Desigualdade triangular. -/
axiom abs_add_le (a b : Rat) : Rat.abs (a + b) <= Rat.abs a + Rat.abs b

/-- A2. Valor absoluto do produto. -/
axiom abs_mul (a b : Rat) : Rat.abs (a * b) = Rat.abs a * Rat.abs b

/-- A3. `|-a| = |a|`. -/
axiom abs_neg (a : Rat) : Rat.abs (-a) = Rat.abs a

/-- A4. Expansão do mapa quadrático. -/
axiom quad_expande (c x : Rat) (hc : Rat.abs c <= 1) (hx : 2 <= Rat.abs x) :
    (3 / 2 : Rat) * Rat.abs x <= Rat.abs (x * x + c)

/-- A5. `(3/2)ⁿ` é ilimitado. -/
axiom pow_sem_limite (M : Rat) : exists n : Nat, M < (3 / 2 : Rat) ^ n

/-- A6. Propriedade arquimediana dos racionais. -/
axiom arquimediano (M : Rat) : exists n : Nat, M < (n : Rat)

/-- A7. Monotonia da multiplicação por fator não-negativo. -/
axiom mul_le_mul_right (k a b : Rat) (hk : 0 <= k) (h : a <= b) : k * a <= k * b

/-- A8. Comutação parcial: `a*(b*c) = b*(a*c)`. -/
axiom mul_swap (a b c : Rat) : a * (b * c) = b * (a * c)

/-- A9. `0 < 3/2`. -/
axiom tres_meios_pos : 0 < (3 / 2 : Rat)

/-- A10. `1 ≤ (3/2)ⁿ`. -/
axiom pow_ge_one (n : Nat) : (1 : Rat) <= (3 / 2 : Rat) ^ n

/-- A11. Transitividade: `a < b → b ≤ c → a < c`. -/
axiom lt_of_lt_of_le (a b c : Rat) (h1 : a < b) (h2 : b <= c) : a < c

/-- A12. Transitividade: `a ≤ b → b ≤ c → a < c` com `a < c` dado `a < c`. -/
axiom le_lt_trans (a b c : Rat) (h1 : a <= b) (h2 : b < c) : a < c

/-- A13. `1 ≤ 2`. -/
axiom um_le_dois : (1 : Rat) <= 2

/-- A14. `|0| = 0`. -/
axiom abs_zero : Rat.abs 0 = 0

/-- A15. `0 ≤ (3/2)ⁿ`. -/
axiom pow_nonneg (n : Nat) : 0 <= (3 / 2 : Rat) ^ n

end ChaosBasins
