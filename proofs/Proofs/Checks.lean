import Proofs.Identities
/-!
# Helpers for the generated data checks

Everything here is exact integer arithmetic. A published figure that is *rounded* to a
displayed precision is checked with `roundsTo`, which says "the exact value `x / scale`
rounds to `shown`" without any floating point.
-/
namespace Proofs

/-- `shown` is `x / scale` rounded to the nearest integer (ties allowed either way).
Requires `scale > 0`. Example: a percentage shown to 2 decimals as 166 (=1.66%) and
exact value `eo*100/gdp`: `roundsTo (eo*10000) gdp 166`. -/
def roundsTo (x scale shown : Int) : Bool :=
  decide ((2 * shown - 1) * scale ≤ 2 * x ∧ 2 * x ≤ (2 * shown + 1) * scale)

/-- `a` and `b` differ by at most `tol`. -/
def within (tol a b : Int) : Bool :=
  decide (-tol ≤ a - b ∧ a - b ≤ tol)

/-- Quarterly sector net lending/borrowing (NZ$m, Stats NZ institutional sector accounts,
experimental) plus the consolidated "net lending to the rest of the world". -/
structure SecQ where
  nfc : Int   -- non-financial business enterprises
  fin : Int   -- financial business enterprises
  cg  : Int   -- central government
  lg  : Int   -- local government
  np  : Int   -- non-profit institutions serving households
  hh  : Int   -- households
  row : Int   -- rest of the world (as published, + = rest of world lends to NZ)
  cons : Int  -- consolidated accounts: net lending to the rest of the world (+ = NZ lends)
  deriving DecidableEq, Repr

def SecQ.domestic (s : SecQ) : Int := s.nfc + s.fin + s.cg + s.lg + s.np + s.hh
/-- If sector accounting were complete this would be exactly zero. -/
def SecQ.total (s : SecQ) : Int := s.domestic + s.row

def sumSec : List SecQ → SecQ
  | [] => ⟨0, 0, 0, 0, 0, 0, 0, 0⟩
  | s :: ss =>
    let r := sumSec ss
    ⟨s.nfc + r.nfc, s.fin + r.fin, s.cg + r.cg, s.lg + r.lg, s.np + r.np, s.hh + r.hh,
     s.row + r.row, s.cons + r.cons⟩

/-- Total is additive: summing quarters and then totalling equals totalling then summing. -/
theorem sumSec_total (ss : List SecQ) :
    (sumSec ss).total = (ss.map SecQ.total).sum := by
  induction ss with
  | nil => rfl
  | cons s ss ih =>
    simp only [sumSec, SecQ.total, SecQ.domestic, List.map_cons, List.sum_cons] at *
    omega

def sumList (l : List Int) : Int := l.sum

end Proofs
