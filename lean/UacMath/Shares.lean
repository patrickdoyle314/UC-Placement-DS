/-
§1, §2, §9: shares and reconciliation.
  * p_s = y_s / Y sums to 1 when Y > 0;
  * county shares within a state plus the "other" share sum to 1 (y_s > 0);
  * the matched-category "other" of §9, 1 − ∑_{c ∈ K} q_c, makes the categories sum to 1;
  * expected releases N × π̂_s sum to N, and a county's national figure is
    N × (state share) × (county share within the state).
-/
import Mathlib

open Finset

namespace UacMath

variable {ι : Type*}

theorem shares_sum_one (S : Finset ι) (y : ι → ℝ) (hY : 0 < ∑ s ∈ S, y s) :
    ∑ s ∈ S, y s / (∑ r ∈ S, y r) = 1 := by
  rw [← Finset.sum_div]
  exact div_self hY.ne'

/-- Listed county shares plus the remainder's share sum to one (§2). -/
theorem county_shares_sum_one (L : Finset ι) (yc : ι → ℝ) (ys : ℝ) (hys : 0 < ys) :
    ∑ c ∈ L, yc c / ys + (ys - ∑ c ∈ L, yc c) / ys = 1 := by
  rw [← Finset.sum_div, ← add_div]
  have e : ∑ c ∈ L, yc c + (ys - ∑ c ∈ L, yc c) = ys := by ring
  rw [e, div_self hys.ne']

/-- §9's matched-category remainder makes the categories sum to one by construction. -/
theorem matched_other_sum_one (K : Finset ι) (q : ι → ℝ) :
    ∑ c ∈ K, q c + (1 - ∑ c ∈ K, q c) = 1 := by ring

/-- Expected releases sum to the national scenario when the shares sum to one (§1). -/
theorem expected_sum (S : Finset ι) (π : ι → ℝ) (N : ℝ) (h : ∑ s ∈ S, π s = 1) :
    ∑ s ∈ S, N * π s = N := by
  rw [← Finset.mul_sum, h, mul_one]

/-- Two-level split: summing county figures N·π_s·φ_c over a state gives N·π_s. -/
theorem county_expected_sum (K : Finset ι) (φ : ι → ℝ) (N πs : ℝ) (h : ∑ c ∈ K, φ c = 1) :
    ∑ c ∈ K, N * πs * φ c = N * πs := by
  rw [← Finset.mul_sum, h, mul_one]

end UacMath
