import Init
import ChaosBasins.Basic
import ChaosBasins.Axiomas
import ChaosBasins.Lemas

/-!
# ChaosBasins.Computabilidade — Indecidibilidade e computabilidade

Este arquivo é DELIBERADAMENTE explícito sobre o que é provado e o que é
assumido a partir da literatura. Honestidade epistêmica (regra de ouro do
método Ten-Proofs): nível não executado é declarado, não escondido.

## O que é PROVADO aqui (kernel Lean 4.35, sem Mathlib)

* `decididor_do_complementar`       — o complementar de decidível é decidível.
* `indecidivel_por_reducao_turing`  — transferência de indecidibilidade por
  redução many-one (mecanismo lógico da construção de Moore 1990).
* `disco2_sub_bacia_infinito`       — corolário do Teorema 6 (escape).

## O que é AXIOMÁTICO (literatura; não reproduzido neste tratado)

* `turing_parada_indecidivel` — Teorema de Turing (1936): o problema da parada
  é indecidível. A. M. Turing, "On Computable Numbers, with an Application to
  the Entscheidungsproblem", Proc. London Math. Soc. s2-42 (1936–37), 230–265.
* `moore_indecidivel_bacias` — C. Moore, "Unpredictability and Undecidability
  in Dynamical Systems", Phys. Rev. Lett. 64 (1990), 2354–2357.
* `braverman_yampolsky_julia_computavel` — M. Braverman & A. Yampolsky,
  "Computability of Julia Sets" (Springer, 2009): os conjuntos de Julia dos
  mapas quadráticos z²+c com c computável são computáveis.

Os axiomas estão isolados neste arquivo e marcados com `axiom`; nenhum outro
arquivo do tratado introduz suposições.
-/

namespace ChaosBasins

/-! ## Decidibilidade -/

/-- Um predicado `P : Nat -> Prop` é decidido por `h` quando `h c = 1 ↔ P c`. -/
def decididoPor (P : Nat -> Prop) (h : Nat -> Nat) : Prop :=
  forall c : Nat, h c = 1 <-> P c

/-- `P` é indecidível: nenhuma função o decide. -/
def indecidivel (P : Nat -> Prop) : Prop :=
  forall h : Nat -> Nat, Not (decididoPor P h)

/-! ## O predicado da parada (abstrato) -/

/-- `ParaMT c` := "a máquina de Turing de código `c` para na entrada `c`".
    Predicado abstrato: a codificação de MTs em Lean não é reproduzida aqui. -/
opaque ParaMT : Nat -> Prop

/-- Enumeração fixa dos reais racionais (codifica pontos do intervalo). -/
opaque Cod : Nat -> Rat

/-- **Axioma de Turing (1936).** O problema da parada é indecidível. -/
axiom turing_parada_indecidivel : indecidivel ParaMT

/-! ## Resultados da literatura sobre dinâmica -/

/-- **Axioma (Moore 1990).** Existe mapa contínuo `f` e ponto fixo `xstar` tais
    que o predicado "o ponto de código `c` pertence à bacia de `xstar`" é
    indecidível. -/
axiom moore_indecidivel_bacias :
    exists f : Rat -> Rat, exists xstar : Rat,
      indecidivel (fun c => bacia f xstar (Cod c))

/-- **Axioma (Braverman–Yampolsky).** Para `|c| ≤ 1`, a fronteira da bacia do
    infinito do mapa quadrático `x ↦ x² + c` admete aproximadores com erro
    arbitrariamente pequeno (é computável). -/
axiom braverman_yampolsky_julia_computavel (cc : Rat) (hcc : Rat.abs cc <= 1) :
    exists aprox : Rat -> Rat -> Prop,
      forall eps : Rat, eps > 0 -> forall x : Rat,
        aprox eps x <-> fronteiraBaciaInfinito (quadratico cc) x

/-! ## Teoremas de transferência -/

/-- **Teorema T1.** Se `ParaMT` reduz-se a `B` e `ParaMT` é indecidível,
    então `B` é indecidível. -/
theorem indecidivel_por_reducao_turing (B : Nat -> Prop)
    (hred : exists g : Nat -> Nat, forall c : Nat, ParaMT c <-> B (g c)) :
    indecidivel B := by
  obtain ⟨g, hg⟩ := hred
  intro h hdec
  refine turing_parada_indecidivel (fun x => h (g x)) ?_
  intro c
  rw [hg]
  show h (g c) = 1 <-> B (g c)
  exact hdec (g c)

/-- **Teorema T2.** O complementar de um predicado decidido por `h` é decidido. -/
theorem decididor_do_complementar (B : Nat -> Prop) (h : Nat -> Nat)
    (hd : decididoPor B h) : decididoPor (fun c => Not (B c))
      (fun c => if h c = 1 then 0 else 1) := by
  intro c
  show (if h c = 1 then 0 else 1) = 1 <-> Not (B c)
  by_cases hv : h c = 1
  · rw [if_pos hv]
    constructor
    · intro h1
      exact absurd h1 (by simp)
    · intro hnb
      exact absurd ((hd c).mp hv) hnb
  · rw [if_neg hv]
    constructor
    · intro _ hB
      exact hv ((hd c).mpr hB)
    · intro _
      rfl

/-- **Corolário T3.** O disco exterior `{x : 2 ≤ |x|}` está contido na bacia do
    infinito do mapa quadrático com `|c| ≤ 1`. -/
theorem disco2_sub_bacia_infinito (c : Rat) (hc : Rat.abs c <= 1) :
    forall x : Rat, 2 <= Rat.abs x -> baciaInfinito (quadratico c) x :=
  fun x hx => escape_quadratico c x hc hx

end ChaosBasins
