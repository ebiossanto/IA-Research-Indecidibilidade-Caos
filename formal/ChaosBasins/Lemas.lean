import Init
import ChaosBasins.Basic
import ChaosBasins.Axiomas

/-!
# ChaosBasins.Lemas — Lemas e teoremas derivados

Todos os resultados deste arquivo são DERIVADOS (provas construtivas) a partir
das definições de `ChaosBasins.Basic` e dos axiomas elementares de
`ChaosBasins.Axiomas`. Nenhum `sorry`, nenhum `axiom` novo.

Rastreabilidade: `traceability/MATH_CODE_MAP.md` (L1–L8).
-/

namespace ChaosBasins

/-! ### L1. Iterada de um ponto fixo -/

/-- **Lema 1.** Se `xstar` é ponto fixo de `f`, então `fⁿ(xstar) = xstar` para todo `n`. -/
theorem iterate_ponto_fixo (f : Rat -> Rat) (xstar : Rat)
    (h : pontoFixo f xstar) (n : Nat) : iterate f n xstar = xstar := by
  induction n with
  | zero => rfl
  | succ n ih =>
      show f (iterate f n xstar) = xstar
      rw [ih, h]

/-! ### L1b. A iterada comuta com `f` -/

/-- **Lema 1b.** `fⁿ(f(x)) = f(fⁿ(x))`. -/
theorem iterate_shift (f : Rat -> Rat) (x : Rat) (m : Nat) :
    iterate f m (f x) = f (iterate f m x) := by
  induction m with
  | zero => rfl
  | succ m ih =>
      show f (iterate f m (f x)) = f (f (iterate f m x))
      rw [ih]

/-! ### L2. O ponto fixo pertence à sua bacia -/

/-- **Lema 2.** Se `xstar` é ponto fixo de `f`, então `xstar ∈ Bacia f xstar`. -/
theorem ponto_fixo_na_bacia (f : Rat -> Rat) (xstar : Rat)
    (h : pontoFixo f xstar) : bacia f xstar xstar := by
  intro eps heps
  refine ⟨0, fun n _ => ?_⟩
  rw [iterate_ponto_fixo f xstar h n]
  have hs : xstar - xstar = 0 := Rat.sub_self
  rw [hs, abs_zero]
  exact heps

/-! ### L3. Invariância da bacia -/

/-- **Lema 3 (invariância).** Se `x ∈ Bacia f xstar`, então `f(x) ∈ Bacia f xstar`. -/
theorem bacia_invariante (f : Rat -> Rat) (xstar x : Rat)
    (h : bacia f xstar x) : bacia f xstar (f x) := by
  intro eps heps
  obtain ⟨N, hN⟩ := h eps heps
  refine ⟨N, fun n hn => ?_⟩
  have heq : iterate f n (f x) = iterate f (n + 1) x := by
    rw [iterate_shift f x n]
    rfl
  rw [heq]
  exact hN (n + 1) (by omega)

/-! ### L4. Atrator contém o próprio ponto fixo -/

/-- **Lema 4.** Se `xstar` é atrator, então `xstar` pertence à sua bacia. -/
theorem atrator_contem_ponto (f : Rat -> Rat) (xstar : Rat)
    (h : atrator f xstar) : bacia f xstar xstar := by
  obtain ⟨d, hd, hconv⟩ := h
  have hy : Rat.abs (xstar - xstar) < d := by
    have hs : xstar - xstar = 0 := Rat.sub_self
    rw [hs, abs_zero]
    exact hd
  exact hconv xstar hy

/-! ### L5. Crescimento geométrico da órbita -/

/-- **Lema 5.** Sob `|c| ≤ 1` e `2 ≤ |x₀|`, vale `(3/2)ⁿ · |x₀| ≤ |fⁿ(x₀)|`.

    Prova por indução em `n`. Caso base é imediato. No passo, usamos o
    axioma A4 (`quad_expande`) para expandir um passo e a monotonia da
    multiplicação (A7) para transferir a cota. -/
theorem iterate_abs_cresce (c x : Rat) (hc : Rat.abs c <= 1) (hx : 2 <= Rat.abs x)
    (n : Nat) :
    (3 / 2 : Rat) ^ n * Rat.abs x <= Rat.abs (iterate (quadratico c) n x) := by
  induction n with
  | zero =>
      have h0 : (3 / 2 : Rat) ^ 0 * Rat.abs x = Rat.abs x := by
        have e : (3 / 2 : Rat) ^ 0 = 1 := Rat.pow_zero _
        rw [e, Rat.one_mul]
      rw [h0]
      exact Rat.le_refl
  | succ n ih =>
      have hstep : iterate (quadratico c) (n + 1) x
          = quadratico c (iterate (quadratico c) n x) := rfl
      rw [hstep]
      -- (a) |x| <= (3/2)^n * |x|
      have hge1 : (1 : Rat) <= (3 / 2 : Rat) ^ n := pow_ge_one n
      have hmono1 : Rat.abs x * 1
          <= Rat.abs x * ((3 / 2 : Rat) ^ n) :=
        mul_le_mul_right (Rat.abs x) 1 ((3 / 2 : Rat) ^ n)
          Rat.abs_nonneg hge1
      have e1 : Rat.abs x * 1 = Rat.abs x := Rat.mul_one _
      have e2 : Rat.abs x * ((3 / 2 : Rat) ^ n)
          = (3 / 2 : Rat) ^ n * Rat.abs x := Rat.mul_comm _ _
      have habsle : Rat.abs x <= (3 / 2 : Rat) ^ n * Rat.abs x := by
        rw [e1, e2] at hmono1
        exact hmono1
      -- (b) 2 <= (3/2)^n * |x|  e  logo  2 <= |f^n x|
      have h2le : (2 : Rat) <= (3 / 2 : Rat) ^ n * Rat.abs x :=
        Rat.le_trans hx habsle
      have hxabs : 2 <= Rat.abs (iterate (quadratico c) n x) :=
        Rat.le_trans h2le ih
      -- (c) um passo da quadrática expande
      have hstep2 : (3 / 2 : Rat) * Rat.abs (iterate (quadratico c) n x)
          <= Rat.abs (quadratico c (iterate (quadratico c) n x)) :=
        quad_expande c _ hc hxabs
      -- (d) transferência da cota pelo passo
      have htrans : (3 / 2 : Rat) * ((3 / 2 : Rat) ^ n * Rat.abs x)
          <= (3 / 2 : Rat) * Rat.abs (iterate (quadratico c) n x) :=
        mul_le_mul_right (3 / 2 : Rat)
          ((3 / 2 : Rat) ^ n * Rat.abs x)
          (Rat.abs (iterate (quadratico c) n x))
          (Rat.le_of_lt tres_meios_pos) ih
      -- (e) rearranjo: (3/2)^n * (3/2) * |x| = (3/2) * ((3/2)^n * |x|)
      have hreord : (3 / 2 : Rat) ^ n * (3 / 2 : Rat) * Rat.abs x
          = (3 / 2 : Rat) * ((3 / 2 : Rat) ^ n * Rat.abs x) := by
        rw [Rat.mul_assoc, mul_swap]
      rw [Rat.pow_succ, hreord]
      exact Rat.le_trans htrans hstep2

/-! ### L6. Teorema de escape -/

/-- **Teorema 6 (escape).** Se `|c| ≤ 1` e `|x₀| ≥ 2`, então `x₀ ∈ BaciaInfinito`.

    Este é o resultado que torna a bacia do infinito explicitamente grande:
    tudo fora do disco de raio 2 escapa para o infinito. -/
theorem escape_quadratico (c x : Rat) (hc : Rat.abs c <= 1) (hx : 2 <= Rat.abs x) :
    escapa (quadratico c) x := by
  intro M
  obtain ⟨n, hn⟩ := pow_sem_limite M
  have hone : (1 : Rat) <= Rat.abs x := Rat.le_trans um_le_dois hx
  have hmono3 : (3 / 2 : Rat) ^ n <= (3 / 2 : Rat) ^ n * Rat.abs x := by
    have h : (3 / 2 : Rat) ^ n * 1 <= (3 / 2 : Rat) ^ n * Rat.abs x :=
      mul_le_mul_right ((3 / 2 : Rat) ^ n) 1 (Rat.abs x)
        (pow_nonneg n) hone
    have e : (3 / 2 : Rat) ^ n * 1 = (3 / 2 : Rat) ^ n := Rat.mul_one _
    rw [e] at h
    exact h
  have h1 : M < (3 / 2 : Rat) ^ n * Rat.abs x :=
    lt_of_lt_of_le M ((3 / 2 : Rat) ^ n) ((3 / 2 : Rat) ^ n * Rat.abs x) hn hmono3
  have h2 : (3 / 2 : Rat) ^ n * Rat.abs x
      <= Rat.abs (iterate (quadratico c) n x) :=
    iterate_abs_cresce c x hc hx n
  exact ⟨n, lt_of_lt_of_le M ((3 / 2 : Rat) ^ n * Rat.abs x)
    (Rat.abs (iterate (quadratico c) n x)) h1 h2⟩

end ChaosBasins
