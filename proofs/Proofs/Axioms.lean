import Proofs
/-! Prints the axioms each key theorem depends on. Expect only Lean's standard
`propext`, `Classical.choice`, `Quot.sound` (or fewer), and no `sorryAx` / `Lean.ofReduceBool`. -/
open Proofs Proofs.Gen
#print axioms bop_identity
#print axioms sum_balanced
#print axioms sectoral_balance
#print axioms three_sector_identity
#print axioms deficit_needs_domestic_dissaving
#print axioms world_ca_sum_zero
#print axioms reported_sum_is_discrepancy
#print axioms total_split
#print axioms nz_quarters_identity_within_1
#print axioms page_waterfall_all
#print axioms sector_sums_nonzero
#print axioms weo_country_sum
#print axioms Proofs.ModelV2.sectors_sum_zero
#print axioms Proofs.ModelV2.ca_eq_S_minus_I
#print axioms Proofs.ModelV2.ca_eq_trade
#print axioms Proofs.ModelV2.label_sound
#print axioms Proofs.ModelV2.model_label_sound
#print axioms sector_sum_is_published_discrepancy
