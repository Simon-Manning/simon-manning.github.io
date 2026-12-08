/-!
# Accounting identities, proved for all inputs

Core Lean 4 only (no Mathlib). All quantities are exact integers
(NZ$ millions for New Zealand data, US$ billions for world data).
`omega` decides linear integer arithmetic, so every proof below is a
complete machine-checked proof, not a numerical test.
-/
namespace Proofs

/-! ## 1. Balance of payments identity (Stats NZ sign convention)

Stats NZ publishes four quarterly lines:
* `ca`  current account balance (negative = deficit)
* `ka`  capital account balance
* `fa`  financial account balance, signed so that **positive = net borrowing
        from the rest of the world** (liabilities incurred minus assets acquired)
* `eo`  net errors and omissions, the balancing item.

The identity is `ca + ka + fa + eo = 0`. -/

/-- The balancing item is *defined* as whatever makes the books add up. -/
def eoOf (ca ka fa : Int) : Int := -(ca + ka + fa)

/-- If net errors and omissions is defined as the balancing item, the BoP identity
holds for every possible ca, ka and fa. This is true by construction. -/
theorem bop_identity (ca ka fa : Int) : ca + ka + fa + eoOf ca ka fa = 0 := by
  unfold eoOf; omega

/-- The balancing item is unique: any `eo` that makes the identity hold equals `eoOf`. -/
theorem eo_unique (ca ka fa eo : Int) (h : ca + ka + fa + eo = 0) : eo = eoOf ca ka fa := by
  unfold eoOf; omega

/-- Plain-English reading. Let `deficit = -(ca + ka)` be what must be financed.
Then the part of the deficit that recorded financing does not explain is exactly `eo`. -/
theorem deficit_split (ca ka fa eo : Int) (h : ca + ka + fa + eo = 0) :
    -(ca + ka) = fa + eo := by omega

/-- Errors and omissions is zero exactly when recorded financing covers the deficit. -/
theorem eo_zero_iff (ca ka fa eo : Int) (h : ca + ka + fa + eo = 0) :
    eo = 0 ↔ fa = -(ca + ka) := by omega

/-- A positive residual means recorded financing is smaller than the recorded deficit. -/
theorem eo_pos_iff (ca ka fa eo : Int) (h : ca + ka + fa + eo = 0) :
    0 < eo ↔ fa < -(ca + ka) := by omega

/-- One quarter of published figures. -/
structure BopQ where
  ca : Int
  ka : Int
  fa : Int
  eo : Int
  deriving DecidableEq, Repr

/-- The identity holds for a quarter. -/
def BopQ.balanced (q : BopQ) : Prop := q.ca + q.ka + q.fa + q.eo = 0

/-- Sum of a list of quarters, line by line (e.g. four quarters = a year-ended figure). -/
def sumBop : List BopQ → BopQ
  | [] => ⟨0, 0, 0, 0⟩
  | q :: qs => let s := sumBop qs; ⟨q.ca + s.ca, q.ka + s.ka, q.fa + s.fa, q.eo + s.eo⟩

/-- Year-ended (or any multi-quarter) totals satisfy the identity if every quarter does. -/
theorem sum_balanced : ∀ qs : List BopQ, (∀ q ∈ qs, q.balanced) → (sumBop qs).balanced
  | [], _ => by simp [sumBop, BopQ.balanced]
  | q :: qs, h => by
    have hq : q.balanced := h q (List.mem_cons_self ..)
    have hs : (sumBop qs).balanced := sum_balanced qs (fun r hr => h r (List.mem_cons_of_mem _ hr))
    unfold BopQ.balanced at *
    simp only [sumBop]
    omega

/-! ## 2. Sectoral balances (S - I = CA)

Domestic accounting with GDP `y`, net income and transfers from abroad `nf`,
consumption `c`, investment `i`, government spending `g`, taxes net of transfers `t`,
exports `x`, imports `m`. The only economics assumed is the expenditure identity
for GDP: `y = c + i + g + x - m`. -/

/-- Current account = net exports plus net income and transfers from abroad. -/
def currentAccount (x m nf : Int) : Int := x - m + nf

/-- Private saving: income after tax, less consumption. -/
def privateSaving (y nf t c : Int) : Int := y + nf - t - c

/-- Private balance (saving minus investment) and government balance (taxes minus spending). -/
def privateBalance (y nf t c i : Int) : Int := privateSaving y nf t c - i
def govBalance (t g : Int) : Int := t - g

/-- **S - I = CA.** Private balance plus government balance equals the current account. -/
theorem sectoral_balance (y nf t c i g x m : Int) (hy : y = c + i + g + x - m) :
    privateBalance y nf t c i + govBalance t g = currentAccount x m nf := by
  unfold privateBalance privateSaving govBalance currentAccount; omega

/-- **Three-sector identity.** The foreign sector's balance is minus the current account.
Private + government + foreign balances are exactly zero, whatever the numbers. -/
theorem three_sector_identity (y nf t c i g x m : Int) (hy : y = c + i + g + x - m) :
    privateBalance y nf t c i + govBalance t g + (-(currentAccount x m nf)) = 0 := by
  have := sectoral_balance y nf t c i g x m hy
  omega

/-- A current-account deficit forces the private or the government sector to run a deficit
(spend more than it earns). There is no third place for it to go. -/
theorem deficit_needs_domestic_dissaving (y nf t c i g x m : Int)
    (hy : y = c + i + g + x - m) (hd : currentAccount x m nf < 0) :
    privateBalance y nf t c i < 0 ∨ govBalance t g < 0 := by
  have := sectoral_balance y nf t c i g x m hy
  omega

/-- If the government balance is fixed, the private sector's balance moves one-for-one
with the current account. -/
theorem private_balance_tracks_ca (y nf t c i g x m : Int) (hy : y = c + i + g + x - m)
    (hg : govBalance t g = 0) :
    privateBalance y nf t c i = currentAccount x m nf := by
  have := sectoral_balance y nf t c i g x m hy
  omega

/-- General form for any list of sector balances: if the foreign sector is recorded as
minus the sum of the others, everything sums to zero. -/
theorem sectors_sum_zero (domestic : List Int) :
    domestic.sum + (-(domestic.sum)) = 0 := by omega

/-! ## 3. World current accounts sum to zero (the "trade with Mars" identity)

Suppose every cross-border transaction is recorded once, with the same value, by both
sides. `t i j` is the value that country `i` sells to (or pays to) country `j`.
Country `i`'s current account is what it receives minus what it pays. -/

/-- Sum of `f 0 + f 1 + ... + f (n-1)`. -/
def sumTo (n : Nat) (f : Nat → Int) : Int :=
  match n with
  | 0 => 0
  | n + 1 => sumTo n f + f n

theorem sumTo_add (n : Nat) (f g : Nat → Int) :
    sumTo n (fun k => f k + g k) = sumTo n f + sumTo n g := by
  induction n with
  | zero => simp [sumTo]
  | succ n ih => simp only [sumTo, ih]; omega

theorem sumTo_sub (n : Nat) (f g : Nat → Int) :
    sumTo n (fun k => f k - g k) = sumTo n f - sumTo n g := by
  induction n with
  | zero => simp [sumTo]
  | succ n ih => simp only [sumTo, ih]; omega

/-- Order of a double sum does not matter. -/
theorem sumTo_comm (a b : Nat) (f : Nat → Nat → Int) :
    sumTo a (fun i => sumTo b (fun j => f i j)) =
    sumTo b (fun j => sumTo a (fun i => f i j)) := by
  induction a with
  | zero =>
    have : ∀ b : Nat, sumTo b (fun _ => (0 : Int)) = 0 := by
      intro b; induction b with
      | zero => rfl
      | succ b ih => simp only [sumTo, ih]; omega
    simp [sumTo, this]
  | succ a ih =>
    simp only [sumTo]
    rw [ih]
    have := sumTo_add b (fun j => sumTo a (fun i => f i j)) (fun j => f a j)
    omega

/-- Country `i`'s current account in a consistent bilateral ledger of `n` countries. -/
def worldCA (n : Nat) (t : Nat → Nat → Int) (i : Nat) : Int :=
  sumTo n (fun j => t j i) - sumTo n (fun j => t i j)

/-- **World sum identity.** In a consistently recorded world, current accounts sum to zero:
one country's surplus is exactly the rest's deficit. -/
theorem world_ca_sum_zero (n : Nat) (t : Nat → Nat → Int) :
    sumTo n (worldCA n t) = 0 := by
  unfold worldCA
  rw [sumTo_sub, sumTo_comm]
  omega

/-- Each country reports its balance with a measurement error `e i` (asymmetric
recording, timing, unrecorded flows). Then the sum of reported balances equals exactly the
sum of the errors. So a nonzero world total is purely a measurement discrepancy. -/
theorem reported_sum_is_discrepancy (n : Nat) (t : Nat → Nat → Int) (e : Nat → Int) :
    sumTo n (fun i => worldCA n t i + e i) = sumTo n e := by
  rw [sumTo_add, world_ca_sum_zero]; omega

/-- Surpluses plus deficits (a negative number) equal the total, so
`surpluses - |deficits|` is the world discrepancy. -/
theorem total_split (l : List Int) :
    l.sum = (l.filter (fun x => decide (0 < x))).sum + (l.filter (fun x => decide (x ≤ 0))).sum := by
  induction l with
  | nil => rfl
  | cons a l ih =>
    by_cases h : 0 < a
    · have h2 : ¬ a ≤ 0 := by omega
      simp [List.filter, h, h2, ih]; omega
    · have h' : a ≤ 0 := by omega
      simp [List.filter, h, h', ih]; omega

end Proofs
