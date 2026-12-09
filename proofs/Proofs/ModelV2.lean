/-!
# NZ Economy Explorer, model v2: the accounting core is consistent for every input

Transcribes `v2accounts`, `v2base` and `v2label` from `nz/model.js`. Numbers are exact
rationals (`Rat`, core Lean), so "for every input" means every possible slider setting and
every elasticity value, including ones the sliders cannot reach. The behavioural equations
(how migration, the OCR, productivity, the NZD and the terms of trade turn into the spending
and income deviations `x`) are left completely arbitrary: the theorems hold whatever they
produce. Tactic: `grind` (core Lean's ring and linear-arithmetic solver). No Mathlib.
-/
namespace Proofs.ModelV2

/-- Latest published saving and investment, % of GDP (households, business, government). -/
structure Base where
  sh : Rat
  ih : Rat
  sb : Rat
  ib : Rat
  sg : Rat
  ig : Rat

/-- Import share of extra spending, of extra investment, tax share, households' share. -/
structure Params where
  mImp : Rat
  mInv : Rat
  tau : Rat
  hs : Rat

/-- Deviations from the latest levels, % of GDP: household consumption `xc`, residential
investment `xr`, spending out of terms-of-trade income `xT`, government spending `xg`,
AI/automation investment `xai`, households' extra import bill from the NZD `xfx`,
terms-of-trade income gain `gT`, exporters' NZ$ income from the NZD `gfx`. -/
structure Dev where
  xc : Rat
  xr : Rat
  xT : Rat
  xg : Rat
  xai : Rat
  xfx : Rat
  gT : Rat
  gfx : Rat

variable (b : Base) (p : Params) (x : Dev)

/-- Domestic income created by extra spending, plus income gains from abroad. -/
def inc : Rat := (1 - p.mImp) * (x.xc + x.xr + x.xT + x.xg) + (1 - p.mInv) * x.xai + x.gT + x.gfx

def Sh : Rat := b.sh - x.xc - x.xT - x.xfx + p.hs * (1 - p.tau) * inc p x
def Ih : Rat := b.ih + x.xr
def Sb : Rat := b.sb + (1 - p.hs) * (1 - p.tau) * inc p x
def Ib : Rat := b.ib + x.xai
def Sg : Rat := b.sg - x.xg + p.tau * inc p x
def Ig : Rat := b.ig

def Bh : Rat := Sh b p x - Ih b x
def Bb : Rat := Sb b p x - Ib b x
def Bg : Rat := Sg b p x - Ig b

/-- The model's current account: the sum of the three sector balances. -/
def ca : Rat := Bh b p x + Bb b p x + Bg b p x
/-- The rest of the world's balance (its net lending to NZ). -/
def foreign : Rat := -(ca b p x)

/-- Current account at the latest data (no deviations). -/
def ca0 : Rat := (b.sh - b.ih) + (b.sb - b.ib) + (b.sg - b.ig)

/-- The same current account computed the other way: trade and income flows with the rest of
the world. Income gains from abroad, minus the import content of extra spending, minus the
extra import bill. -/
def caTrade : Rat :=
  ca0 b + x.gT + x.gfx - p.mImp * (x.xc + x.xr + x.xT + x.xg) - p.mInv * x.xai - x.xfx

/-- **Sector balances sum to zero**: households + business + government + rest of world = 0,
for every input. -/
theorem sectors_sum_zero : Bh b p x + Bb b p x + Bg b p x + foreign b p x = 0 := by
  unfold foreign ca; grind

/-- **CA = S − I**: private saving minus private investment, plus the government balance. -/
theorem ca_eq_S_minus_I :
    ca b p x = ((Sh b p x + Sb b p x) - (Ih b x + Ib b x)) + (Sg b p x - Ig b) := by
  unfold ca Bh Bb Bg; grind

/-- Total national saving minus total investment equals the current account. -/
theorem ca_eq_national_S_minus_I :
    ca b p x = (Sh b p x + Sb b p x + Sg b p x) - (Ih b x + Ib b x + Ig b) := by
  unfold ca Bh Bb Bg; grind

/-- **No leak.** The sector-balance current account equals the trade-and-income current
account exactly, for every input. Every movement in the current account is matched by
saving or investment in some domestic sector; there is no mean-reversion or other term that
bypasses them. -/
theorem ca_eq_trade : ca b p x = caTrade b p x := by
  unfold ca caTrade ca0 Bh Bb Bg Sh Ih Sb Ib Sg Ig inc; grind

/-- The terms of trade and the NZD act only through saving and investment: the change in
the current account is the sum of the changes in the three sector balances. -/
theorem ca_change_is_sector_changes :
    ca b p x - ca0 b = (Bh b p x - (b.sh - b.ih)) + (Bb b p x - (b.sb - b.ib)) + (Bg b p x - (b.sg - b.ig)) := by
  unfold ca ca0; grind

/-- Calibration: business saving is set as the residual that reproduces the latest current
account `c` (`v2base`). Then with no deviations the model's current account is `c` exactly. -/
theorem calibration (c sh ih ib sg ig : Rat) :
    ca0 ⟨sh, ih, c - (sh - ih) - (sg - ig) + ib, ib, sg, ig⟩ = c := by
  unfold ca0; grind

/-- Zero deviations reproduce the starting current account. -/
theorem no_shock (h : x = ⟨0, 0, 0, 0, 0, 0, 0, 0⟩) : ca b p x = ca0 b := by
  rw [ca_eq_trade]; subst h; unfold caTrade; grind

/-! ## The "largest borrower" label (`v2label`) -/

inductive Label | surplus | households | business | government
  deriving DecidableEq, Repr

def label (bh bb bg : Rat) : Label :=
  if 0 ≤ bh + bb + bg then .surplus
  else if bh ≤ bb ∧ bh ≤ bg then .households
  else if bb ≤ bg then .business
  else .government

def balanceOf (bh bb bg : Rat) : Label → Rat
  | .surplus => bh + bb + bg
  | .households => bh
  | .business => bb
  | .government => bg

/-- **The label is never wrong.** Whenever the current account is in deficit, the sector the
label names really is borrowing (its balance is negative), so "Neither" can no longer occur. -/
theorem label_sound (bh bb bg : Rat) (hd : bh + bb + bg < 0) :
    label bh bb bg ≠ .surplus ∧ balanceOf bh bb bg (label bh bb bg) < 0 := by
  unfold label
  by_cases h0 : 0 ≤ bh + bb + bg
  · exact absurd h0 (by grind)
  · simp only [h0, ite_false]
    by_cases h1 : bh ≤ bb ∧ bh ≤ bg
    · simp only [h1, and_self, ite_true, balanceOf]; constructor
      · intro h; cases h
      · grind
    · simp only [h1, ite_false]
      by_cases h2 : bb ≤ bg
      · simp only [h2, ite_true, balanceOf]; constructor
        · intro h; cases h
        · grind
      · simp only [h2, ite_false, balanceOf]; constructor
        · intro h; cases h
        · grind

/-- Applied to the model: for every input, if the model's current account is negative, the
labelled sector's balance is negative. -/
theorem model_label_sound (hd : ca b p x < 0) :
    balanceOf (Bh b p x) (Bb b p x) (Bg b p x) (label (Bh b p x) (Bb b p x) (Bg b p x)) < 0 :=
  (label_sound _ _ _ (by unfold ca at hd; exact hd)).2

end Proofs.ModelV2
