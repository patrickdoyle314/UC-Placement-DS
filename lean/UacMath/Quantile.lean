/-
§10–12: the 80% range is [Q_{0.10}, Q_{0.90}] of the D simulated draws, and the
school-age range is the release range times f.

We use the order-statistic characterization of a τ-quantile of draws x_1..x_D:
  q is a τ-quantile  ⇔  #{d : x_d < q} ≤ τ·D ≤ #{d : x_d ≤ q}.
(Every common definition, including numpy's default linear interpolation, returns a
value in the interval this characterizes at the order statistics; interpolation also
commutes with scaling, but that is not formalized here.)

Theorem: any strictly increasing map g sends a τ-quantile of x to a τ-quantile of g∘x.
Corollary: for f > 0, f·q is a τ-quantile of f·x. So multiplying the release range by
f gives exactly the percentile range of the school-age draws, and since f ≤ 1 and
releases ≥ 0 it never exceeds the release range.
-/
import Mathlib

open Finset

namespace UacMath

variable {D : ℕ}

/-- `q` is a τ-quantile of the draws `x`. -/
def IsQuantile (τ : ℝ) (x : Fin D → ℝ) (q : ℝ) : Prop :=
  ((univ.filter (fun d => x d < q)).card : ℝ) ≤ τ * D ∧
    τ * D ≤ ((univ.filter (fun d => x d ≤ q)).card : ℝ)

theorem IsQuantile.map_strictMono {τ : ℝ} {x : Fin D → ℝ} {q : ℝ} {g : ℝ → ℝ}
    (hg : StrictMono g) (h : IsQuantile τ x q) : IsQuantile τ (fun d => g (x d)) (g q) := by
  unfold IsQuantile at *
  have h1 : univ.filter (fun d => g (x d) < g q) = univ.filter (fun d => x d < q) :=
    Finset.filter_congr (fun d _ => hg.lt_iff_lt)
  have h2 : univ.filter (fun d => g (x d) ≤ g q) = univ.filter (fun d => x d ≤ q) :=
    Finset.filter_congr (fun d _ => hg.le_iff_le)
  rw [h1, h2]
  exact h

/-- Percentiles commute with multiplication by a positive constant. -/
theorem IsQuantile.mul_left {τ : ℝ} {x : Fin D → ℝ} {q f : ℝ} (hf : 0 < f)
    (h : IsQuantile τ x q) : IsQuantile τ (fun d => f * x d) (f * q) :=
  h.map_strictMono (g := fun t => f * t) (strictMono_mul_left_of_pos hf)

/-- The scaled range is a valid 80% range for school-age, and lies inside the release
range when 0 < f ≤ 1 and the release percentiles are nonnegative. -/
theorem school_range {x : Fin D → ℝ} {lo hi f : ℝ} (hf : 0 < f) (hf1 : f ≤ 1)
    (hlo : IsQuantile 0.1 x lo) (hhi : IsQuantile 0.9 x hi) (hlo0 : 0 ≤ lo) (hhi0 : 0 ≤ hi) :
    IsQuantile 0.1 (fun d => f * x d) (f * lo) ∧ IsQuantile 0.9 (fun d => f * x d) (f * hi) ∧
      f * lo ≤ lo ∧ f * hi ≤ hi :=
  ⟨hlo.mul_left hf, hhi.mul_left hf, by nlinarith, by nlinarith⟩

end UacMath
