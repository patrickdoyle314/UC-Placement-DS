/-
§8: "6 wins of 8 happen by luck about 15% of the time".
If each year is an independent fair coin (model no better than naive), the number of
wins is Binomial(8, 1/2), and P(wins ≥ 6) = (C(8,6)+C(8,7)+C(8,8)) / 2^8 = 37/256.
The independence/fair-coin reading is the assumption; the arithmetic is the theorem.
-/
import Mathlib

open Finset

namespace UacMath

/-- Upper tail `P(X ≥ m)` of `X ~ Binomial(n, p)`, as an exact rational. -/
def binomTail (n m : ℕ) (p : ℚ) : ℚ :=
  ∑ k ∈ Finset.Icc m n, (n.choose k : ℚ) * p ^ k * (1 - p) ^ (n - k)

theorem choose_tail_8_6 : ∑ k ∈ Finset.Icc 6 8, Nat.choose 8 k = 37 := by decide

theorem winner_rule_luck : binomTail 8 6 (1 / 2) = 37 / 256 := by
  unfold binomTail
  rw [show Finset.Icc 6 8 = ({6, 7, 8} : Finset ℕ) by decide]
  simp [Finset.sum_insert, Nat.choose]
  norm_num

/-- 37/256 = 0.14453125, i.e. "about 15%" (between 14% and 15%). -/
theorem winner_rule_luck_approx : (14 : ℚ) / 100 < 37 / 256 ∧ (37 : ℚ) / 256 < 15 / 100 := by
  norm_num

end UacMath
