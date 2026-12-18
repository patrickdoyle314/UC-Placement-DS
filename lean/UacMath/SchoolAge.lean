/-
§12: school_age = f × releases, with f = share_{13-17} + λ · share_{0-12}, 8/13 ≤ λ ≤ 1.
Claims formalized:
  * 0 ≤ f ≤ 1 whenever the age shares are a sub-probability and 0 ≤ λ ≤ 1;
  * f is monotone in λ, so the λ-range [8/13, 1] maps to the f-range [f(8/13), f(1)];
  * school-age never exceeds releases;
  * a range scales: if [lo, hi] is the release range, [f·lo, f·hi] is the school-age
    range (see Quantile.lean for why percentiles of f·x are f times percentiles of x).
The repo's current point estimate λ = 0.863 (AS-35) lies inside [8/13, 1]; checked below.
-/
import Mathlib

namespace UacMath

/-- School-age fraction from ORR's age groups. -/
def schoolFrac (s1317 s012 lam : ℝ) : ℝ := s1317 + lam * s012

theorem schoolFrac_nonneg {s1317 s012 lam : ℝ} (h1 : 0 ≤ s1317) (h2 : 0 ≤ s012)
    (hl : 0 ≤ lam) : 0 ≤ schoolFrac s1317 s012 lam := by
  unfold schoolFrac; positivity

theorem schoolFrac_le_one {s1317 s012 lam : ℝ} (h2 : 0 ≤ s012)
    (hsum : s1317 + s012 ≤ 1) (hl : lam ≤ 1) : schoolFrac s1317 s012 lam ≤ 1 := by
  unfold schoolFrac
  nlinarith

theorem schoolFrac_mono {s1317 s012 l l' : ℝ} (h2 : 0 ≤ s012) (hl : l ≤ l') :
    schoolFrac s1317 s012 l ≤ schoolFrac s1317 s012 l' := by
  unfold schoolFrac
  nlinarith

/-- The λ-range [8/13, 1] gives the f-range [f(8/13), f(1)]. -/
theorem schoolFrac_range {s1317 s012 lam : ℝ} (h2 : 0 ≤ s012)
    (hlo : 8 / 13 ≤ lam) (hhi : lam ≤ 1) :
    schoolFrac s1317 s012 (8 / 13) ≤ schoolFrac s1317 s012 lam ∧
      schoolFrac s1317 s012 lam ≤ schoolFrac s1317 s012 1 :=
  ⟨schoolFrac_mono h2 hlo, schoolFrac_mono h2 hhi⟩

theorem lambda_point_in_range : (8 : ℝ) / 13 ≤ 0.863 ∧ (0.863 : ℝ) ≤ 1 := by norm_num

/-- School-age never exceeds releases. -/
theorem school_le_releases {f x : ℝ} (hf1 : f ≤ 1) (hx : 0 ≤ x) : f * x ≤ x := by
  nlinarith

theorem school_nonneg {f x : ℝ} (hf0 : 0 ≤ f) (hx : 0 ≤ x) : 0 ≤ f * x :=
  mul_nonneg hf0 hx

/-- The expected value scales: mean of f·x over D draws is f times the mean. -/
theorem mean_scale {D : ℕ} (f : ℝ) (x : Fin D → ℝ) :
    (1 / (D : ℝ)) * ∑ d, f * x d = f * ((1 / (D : ℝ)) * ∑ d, x d) := by
  rw [← Finset.mul_sum]; ring

end UacMath
