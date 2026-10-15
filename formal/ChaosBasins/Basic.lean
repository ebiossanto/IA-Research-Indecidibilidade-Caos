import Init

/-!
# ChaosBasins.Basic — Definições fundamentais

Tratado formal da questão em aberto:

    Seja `f` um mapa polinomial e `xstar` um ponto fixo.
    A bacia de atração é `B(xstar) = {x | fⁿ(x) → xstar}`.
    Investiga-se se `∂B(xstar)` pode ser estritamente não-recursivo.

Este arquivo fixa as DEFINIÇÕES com as quais todas as demais partes do
trabalho (experimentos, testes, certificação) se comprometem.

Nota de implementação: o tratado é escrito sobre `Rat` (números racionais),
disponível no núcleo do Lean 4 sem dependências externas. Isso mantém
`lake build` autossuficiente e verificável em qualquer máquina. A teoria é
redestinável a `Real` sem alteração conceitual.

Rastreabilidade: `traceability/MATH_CODE_MAP.md` (D1–D6).
-/

namespace ChaosBasins

/-! ## D1. Iterada de um mapa -/

/-- A n-ésima iterada de `f` aplicada a `x`. -/
def iterate (f : Rat -> Rat) : Nat -> Rat -> Rat
  | 0, x => x
  | n + 1, x => f (iterate f n x)

@[simp] theorem iterate_add (f : Rat -> Rat) (m k : Nat) (x : Rat) :
    iterate f (m + k) x = iterate f k (iterate f m x) := by
  induction k generalizing x with
  | zero => rfl
  | succ k ih =>
      have h : m + (k + 1) = (m + k) + 1 := by omega
      rw [h]
      show f (iterate f (m + k) x) = iterate f (k + 1) (iterate f m x)
      rw [ih]
      rfl

/-! ## D2. Convergência e escape -/

/-- `fⁿ(x) → xstar`: para todo ε > 0 existe N tal que, para todo n ≥ N,
    `|fⁿ(x) − xstar| < ε`. -/
def converge (f : Rat -> Rat) (x0 xstar : Rat) : Prop :=
  forall eps : Rat, eps > 0 ->
    exists N : Nat, forall n : Nat, n >= N -> Rat.abs (iterate f n x0 - xstar) < eps

/-- Escape: a órbita supera todo limite (bacia do infinito). -/
def escapa (f : Rat -> Rat) (x0 : Rat) : Prop :=
  forall M : Rat, exists n : Nat, M < Rat.abs (iterate f n x0)

/-! ## D3. Bacia de atração -/

/-- **Definição 3.1 (Bacia).** Conjunto dos pontos cuja órbita converge a `xstar`. -/
def bacia (f : Rat -> Rat) (xstar : Rat) : Rat -> Prop := fun x => converge f x xstar

/-- **Definição 3.2 (Bacia do infinito).** Conjunto dos pontos que escapam. -/
def baciaInfinito (f : Rat -> Rat) : Rat -> Prop := fun x => escapa f x

/-! ## D4. Ponto fixo e atrator -/

/-- **Definição 4.1 (Ponto fixo).** -/
def pontoFixo (f : Rat -> Rat) (xstar : Rat) : Prop := f xstar = xstar

/-- Atrator: ponto fixo que atrai uma vizinhança. -/
def atrator (f : Rat -> Rat) (xstar : Rat) : Prop :=
  exists d : Rat, d > 0 /\ forall y : Rat, Rat.abs (y - xstar) < d -> converge f y xstar

/-! ## D5. Fronteira (caracterização sequencial) -/

/-- **Definição 5.1 (Fronteira sequencial).** `x` está na fronteira de `B` se
    toda vizinhança de `x` contém pontos de `B` e pontos fora de `B`.
    Em espaço métrico, equivale à noção topológica usual de fronteira. -/
def naFronteira (B : Rat -> Prop) (x : Rat) : Prop :=
  forall eps : Rat, eps > 0 ->
    (exists y : Rat, B y /\ Rat.abs (y - x) < eps)
    /\ (exists y : Rat, Not (B y) /\ Rat.abs (y - x) < eps)

/-- Fronteira da bacia de `xstar` — o objeto central da questão. -/
def fronteiraBacia (f : Rat -> Rat) (xstar : Rat) : Rat -> Prop :=
  fun x => naFronteira (bacia f xstar) x

/-- Fronteira da bacia do infinito (`= conjunto de Julia` para `z² + c`). -/
def fronteiraBaciaInfinito (f : Rat -> Rat) : Rat -> Prop :=
  fun x => naFronteira (baciaInfinito f) x

/-! ## D6. Mapas estudados -/

/-- O mapa quadrático canônico `f(x) = x² + c` (restrição real de `z² + c`). -/
def quadratico (c : Rat) : Rat -> Rat := fun x => x * x + c

/-- O mapa cúbico unimodal `f(x) = r·x − x³`. -/
def cubico (r : Rat) : Rat -> Rat := fun x => r * x - x * x * x

end ChaosBasins
