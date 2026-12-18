/-
§3 of the math document: the log score LS_t = (1/Y_t) ∑_s y_{s,t} log p̂_{s,t}.

If each child's state is a draw from the true shares p, the expected log score of a
forecast q is ∑_s p_s log q_s (linearity of expectation with E[y_s] = Y p_s; that
step is the modelling assumption and is not formalized here). The claims:
  * Gibbs' inequality: ∑ p log q ≤ ∑ p log p for any forecast q with positive shares
    (the floor of §3 guarantees positivity);
  * strict propriety: equality only when q = p, so the score cannot be gamed;
  * the even forecast 1/n scores log(1/n) whatever happened (log(1/51) for 51 places).
Conventions: Mathlib has `Real.log 0 = 0`, so `p_s log p_s = 0` when `p_s = 0`,
matching 0 · log 0 = 0.
-/
import Mathlib

open Finset Real

namespace UacMath

variable {ι : Type*} [Fintype ι]

/-- Expected log score of forecast `q` when the true shares are `p`. -/
noncomputable def expectedLogScore (p q : ι → ℝ) : ℝ := ∑ s, p s * Real.log (q s)

/-- Pointwise bound behind Gibbs: `p (log q - log p) ≤ q - p`. -/
lemma gibbs_term (p q : ℝ) (hp : 0 ≤ p) (hq : 0 < q) :
    p * (Real.log q - Real.log p) ≤ q - p := by
  rcases hp.eq_or_lt with h0 | hpos
  · subst h0; simp; exact hq.le
  · have hx : 0 < q / p := div_pos hq hpos
    have h := Real.log_le_sub_one_of_pos hx
    rw [Real.log_div hq.ne' hpos.ne'] at h
    have := mul_le_mul_of_nonneg_left h hpos.le
    have e : p * (q / p) = q := by field_simp
    rw [mul_sub_one, e] at this
    exact this

/-- Strict version: if `q ≠ p` the bound is strict. -/
lemma gibbs_term_strict (p q : ℝ) (hp : 0 ≤ p) (hq : 0 < q) (hne : q ≠ p) :
    p * (Real.log q - Real.log p) < q - p := by
  rcases hp.eq_or_lt with h0 | hpos
  · subst h0; simp; exact hq
  · have hx : 0 < q / p := div_pos hq hpos
    have hx1 : q / p ≠ 1 := by
      intro h; exact hne ((div_eq_one_iff_eq hpos.ne').1 h)
    have h := Real.log_lt_sub_one_of_pos hx hx1
    rw [Real.log_div hq.ne' hpos.ne'] at h
    have := mul_lt_mul_of_pos_left h hpos
    have e : p * (q / p) = q := by field_simp
    rw [mul_sub_one, e] at this
    exact this

/-- Gibbs' inequality: no forecast beats the truth in expected log score. -/
theorem gibbs (p q : ι → ℝ) (hp : ∀ s, 0 ≤ p s) (hq : ∀ s, 0 < q s)
    (hp1 : ∑ s, p s = 1) (hq1 : ∑ s, q s = 1) :
    expectedLogScore p q ≤ expectedLogScore p p := by
  unfold expectedLogScore
  have h : ∑ s, p s * (Real.log (q s) - Real.log (p s)) ≤ ∑ s, (q s - p s) :=
    Finset.sum_le_sum (fun s _ => gibbs_term (p s) (q s) (hp s) (hq s))
  rw [Finset.sum_sub_distrib, hp1, hq1, sub_self] at h
  have h' : ∑ s, p s * (Real.log (q s) - Real.log (p s))
      = ∑ s, p s * Real.log (q s) - ∑ s, p s * Real.log (p s) := by
    rw [← Finset.sum_sub_distrib]
    exact Finset.sum_congr rfl (fun s _ => by ring)
  linarith

/-- Strict propriety: if the forecast differs from the truth, it scores strictly worse. -/
theorem gibbs_strict (p q : ι → ℝ) (hp : ∀ s, 0 ≤ p s) (hq : ∀ s, 0 < q s)
    (hp1 : ∑ s, p s = 1) (hq1 : ∑ s, q s = 1) (hne : q ≠ p) :
    expectedLogScore p q < expectedLogScore p p := by
  unfold expectedLogScore
  obtain ⟨s₀, hs₀⟩ : ∃ s, q s ≠ p s := by
    by_contra h
    push_neg at h
    exact hne (funext h)
  have h : ∑ s, p s * (Real.log (q s) - Real.log (p s)) < ∑ s, (q s - p s) :=
    Finset.sum_lt_sum (fun s _ => gibbs_term (p s) (q s) (hp s) (hq s))
      ⟨s₀, Finset.mem_univ _, gibbs_term_strict _ _ (hp s₀) (hq s₀) hs₀⟩
  rw [Finset.sum_sub_distrib, hp1, hq1, sub_self] at h
  have h' : ∑ s, p s * (Real.log (q s) - Real.log (p s))
      = ∑ s, p s * Real.log (q s) - ∑ s, p s * Real.log (p s) := by
    rw [← Finset.sum_sub_distrib]
    exact Finset.sum_congr rfl (fun s _ => by ring)
  linarith

/-- The even forecast scores `log (1/n)` whatever the true shares are. -/
theorem even_forecast_score (p : ι → ℝ) (hp1 : ∑ s, p s = 1) :
    expectedLogScore p (fun _ => 1 / (Fintype.card ι : ℝ)) = Real.log (1 / Fintype.card ι) := by
  unfold expectedLogScore
  rw [← Finset.sum_mul, hp1, one_mul]

/-- The realized log score is the expected score under the observed shares y/Y:
`(1/Y) ∑ y_s log q_s = ∑ (y_s / Y) log q_s`. So the observed shares themselves would
be the best possible forecast of a year, by Gibbs. -/
theorem realized_eq_expected (y q : ι → ℝ) (Y : ℝ) :
    (1 / Y) * ∑ s, y s * Real.log (q s) = expectedLogScore (fun s => y s / Y) q := by
  unfold expectedLogScore
  rw [Finset.mul_sum]
  exact Finset.sum_congr rfl (fun s _ => by ring)

end UacMath
