/-
§6 of the math document: the softmax link
  μ_t = softmax(α + ρ · log p_{t-1}).
Claims formalized:
  * softmax gives positive shares that sum to 1;
  * adding a constant to every α changes nothing (shift invariance);
  * two α with the same softmax differ by a constant, so the zero-sum
    constraint picks exactly one representative (identifiability);
  * ρ = 1, α = 0 reproduces last year's shares (the naive baseline);
  * ρ = 0 gives softmax(α), the same every year;
  * μ_s ∝ e^{α_s} p_s^ρ, and with α = (1-ρ) log m it is the normalized
    weighted geometric mean m^{1-ρ} p^ρ ("between the two" for 0 < ρ < 1).
-/
import Mathlib

open Finset Real

namespace UacMath

variable {ι : Type*} [Fintype ι]

/-- `softmax z s = exp (z s) / ∑ r, exp (z r)`. -/
noncomputable def softmax (z : ι → ℝ) (s : ι) : ℝ :=
  Real.exp (z s) / ∑ r, Real.exp (z r)

/-- The link function of §6: `softmax (α + ρ · log p)`. -/
noncomputable def link (α : ι → ℝ) (ρ : ℝ) (p : ι → ℝ) : ι → ℝ :=
  softmax (fun s => α s + ρ * Real.log (p s))

section
variable [Nonempty ι]

lemma sum_exp_pos (z : ι → ℝ) : 0 < ∑ r, Real.exp (z r) :=
  Finset.sum_pos (fun r _ => Real.exp_pos (z r)) Finset.univ_nonempty

theorem softmax_pos (z : ι → ℝ) (s : ι) : 0 < softmax z s :=
  div_pos (Real.exp_pos _) (sum_exp_pos z)

theorem softmax_sum_one (z : ι → ℝ) : ∑ s, softmax z s = 1 := by
  unfold softmax
  rw [← Finset.sum_div]
  exact div_self (sum_exp_pos z).ne'

/-- Shift invariance: adding the same number to every coordinate changes nothing. -/
theorem softmax_add_const (z : ι → ℝ) (c : ℝ) :
    softmax (fun s => z s + c) = softmax z := by
  funext s
  unfold softmax
  simp only [Real.exp_add]
  rw [← Finset.sum_mul, mul_div_mul_right _ _ (Real.exp_pos c).ne']

lemma log_softmax (z : ι → ℝ) (s : ι) :
    Real.log (softmax z s) = z s - Real.log (∑ r, Real.exp (z r)) := by
  unfold softmax
  rw [Real.log_div (Real.exp_pos _).ne' (sum_exp_pos z).ne', Real.log_exp]

/-- Identifiability up to a constant: equal softmax ⇒ the inputs differ by a constant. -/
theorem softmax_eq_iff_shift (a b : ι → ℝ) :
    softmax a = softmax b ↔ ∃ c : ℝ, ∀ s, a s = b s + c := by
  constructor
  · intro h
    refine ⟨Real.log (∑ r, Real.exp (a r)) - Real.log (∑ r, Real.exp (b r)), fun s => ?_⟩
    have h1 := log_softmax a s
    have h2 := log_softmax b s
    rw [h] at h1
    linarith
  · rintro ⟨c, hc⟩
    have : a = fun s => b s + c := funext hc
    rw [this, softmax_add_const]

/-- Every α has a zero-sum representative with the same softmax (subtract the mean). -/
theorem exists_zero_sum_rep (α : ι → ℝ) :
    ∃ α' : ι → ℝ, ∑ s, α' s = 0 ∧ softmax α' = softmax α := by
  have hn : (Fintype.card ι : ℝ) ≠ 0 := by exact_mod_cast Fintype.card_ne_zero
  refine ⟨fun s => α s + (-(∑ r, α r) / Fintype.card ι), ?_, softmax_add_const α _⟩
  rw [Finset.sum_add_distrib, Finset.sum_const, Finset.card_univ, nsmul_eq_mul]
  have e : (Fintype.card ι : ℝ) * (-(∑ r, α r) / Fintype.card ι) = -(∑ r, α r) := by
    field_simp
  rw [e]
  ring

/-- ...and it is unique: two zero-sum α with the same softmax are equal. -/
theorem zero_sum_rep_unique (a b : ι → ℝ) (ha : ∑ s, a s = 0) (hb : ∑ s, b s = 0)
    (h : softmax a = softmax b) : a = b := by
  obtain ⟨c, hc⟩ := (softmax_eq_iff_shift a b).1 h
  have hsum : ∑ s, a s = ∑ s, b s + Fintype.card ι * c := by
    simp only [hc, Finset.sum_add_distrib, Finset.sum_const, Finset.card_univ, nsmul_eq_mul]
  have hn : (Fintype.card ι : ℝ) ≠ 0 := by exact_mod_cast Fintype.card_ne_zero
  have hc0 : c = 0 := by
    rw [ha, hb, zero_add] at hsum
    rcases mul_eq_zero.1 hsum.symm with h0 | h0
    · exact absurd h0 hn
    · exact h0
  funext s
  rw [hc s, hc0, add_zero]

/-- ρ = 1 and α = 0 give back last year's shares: the naive baseline is a special case. -/
theorem link_naive (p : ι → ℝ) (hp : ∀ s, 0 < p s) (hsum : ∑ s, p s = 1) :
    link (fun _ => 0) 1 p = p := by
  funext s
  unfold link softmax
  simp only [zero_add, one_mul]
  rw [Real.exp_log (hp s)]
  have : ∑ r, Real.exp (Real.log (p r)) = ∑ r, p r :=
    Finset.sum_congr rfl (fun r _ => Real.exp_log (hp r))
  rw [this, hsum, div_one]

/-- ρ = 0 gives softmax(α), whatever last year's shares were. -/
theorem link_rho_zero (α p : ι → ℝ) : link α 0 p = softmax α := by
  unfold link
  simp only [zero_mul, add_zero]

/-- μ_s ∝ e^{α_s} · p_s^ρ (the right-hand form in §6). -/
theorem link_eq_rpow (α : ι → ℝ) (ρ : ℝ) (p : ι → ℝ) (hp : ∀ s, 0 < p s) (s : ι) :
    link α ρ p s = Real.exp (α s) * p s ^ ρ / ∑ r, Real.exp (α r) * p r ^ ρ := by
  have key : ∀ r, Real.exp (α r + ρ * Real.log (p r)) = Real.exp (α r) * p r ^ ρ := by
    intro r
    rw [Real.exp_add, Real.rpow_def_of_pos (hp r), mul_comm (Real.log (p r)) ρ]
  unfold link softmax
  rw [key s, Finset.sum_congr rfl (fun r _ => key r)]

/-- With long-run level `m` encoded as α = (1-ρ) log m, the link is the normalized
weighted geometric mean of `m` and last year's shares `p`. -/
theorem link_geometric_mean (m p : ι → ℝ) (hm : ∀ s, 0 < m s) (hp : ∀ s, 0 < p s)
    (ρ : ℝ) (s : ι) :
    link (fun r => (1 - ρ) * Real.log (m r)) ρ p s
      = m s ^ (1 - ρ) * p s ^ ρ / ∑ r, m r ^ (1 - ρ) * p r ^ ρ := by
  have key : ∀ r, Real.exp ((1 - ρ) * Real.log (m r)) = m r ^ (1 - ρ) := by
    intro r
    rw [Real.rpow_def_of_pos (hm r), mul_comm]
  rw [link_eq_rpow _ ρ p hp s, key s, Finset.sum_congr rfl (fun r _ => by rw [key r])]

end
end UacMath
