/-
§12 and §10: the 50-release rule. A county gets its own row only if its expected
releases are at least 50; everything else in the state is added to "other counties".
Claims formalized (for any threshold, 50 in the repo):
  * folding preserves the state total (totals still sum);
  * every county shown has expected releases ≥ the threshold;
  * folding is idempotent (applying the rule again changes nothing);
  * "other counties" only grows when counts are nonnegative;
  * with expected releases N × share, a larger national scenario never hides a county
    that a smaller one showed (the shown set is monotone in N).
-/
import Mathlib

open Finset

namespace UacMath.Fold

variable {C : Type*}

/-- Counties (from the candidate list `L`) whose expected releases clear `thr`. -/
noncomputable def shown (L : Finset C) (e : C → ℝ) (thr : ℝ) : Finset C :=
  L.filter (fun c => thr ≤ e c)

/-- Counties folded into "other". -/
noncomputable def hidden (L : Finset C) (e : C → ℝ) (thr : ℝ) : Finset C :=
  L.filter (fun c => ¬ thr ≤ e c)

/-- "Other counties" after folding: the old remainder plus every hidden county. -/
noncomputable def otherAfter (L : Finset C) (e : C → ℝ) (o thr : ℝ) : ℝ :=
  o + ∑ c ∈ hidden L e thr, e c

theorem total_preserved (L : Finset C) (e : C → ℝ) (o thr : ℝ) :
    ∑ c ∈ shown L e thr, e c + otherAfter L e o thr = ∑ c ∈ L, e c + o := by
  unfold otherAfter shown hidden
  have h := Finset.sum_filter_add_sum_filter_not L (fun c => thr ≤ e c) e
  linarith

theorem shown_ge (L : Finset C) (e : C → ℝ) (thr : ℝ) :
    ∀ c ∈ shown L e thr, thr ≤ e c :=
  fun _ hc => (Finset.mem_filter.1 hc).2

theorem shown_subset (L : Finset C) (e : C → ℝ) (thr : ℝ) : shown L e thr ⊆ L :=
  Finset.filter_subset _ _

theorem shown_idem (L : Finset C) (e : C → ℝ) (thr : ℝ) :
    shown (shown L e thr) e thr = shown L e thr := by
  unfold shown
  rw [Finset.filter_filter]
  simp only [and_self]

theorem other_ge (L : Finset C) (e : C → ℝ) (o thr : ℝ) (he : ∀ c, 0 ≤ e c) :
    o ≤ otherAfter L e o thr := by
  unfold otherAfter
  have := Finset.sum_nonneg (fun c (_ : c ∈ hidden L e thr) => he c)
  linarith

/-- Monotone in the national scenario: expected releases are N × q with q ≥ 0. -/
theorem shown_mono_N (L : Finset C) (q : C → ℝ) (hq : ∀ c, 0 ≤ q c) (thr : ℝ)
    {N N' : ℝ} (hN : N ≤ N') :
    shown L (fun c => N * q c) thr ⊆ shown L (fun c => N' * q c) thr := by
  intro c hc
  rw [shown, Finset.mem_filter] at hc ⊢
  exact ⟨hc.1, le_trans hc.2 (mul_le_mul_of_nonneg_right hN (hq c))⟩

end UacMath.Fold
