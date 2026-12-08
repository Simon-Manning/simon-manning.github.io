# Proof-checked layer for "Does it add up?" and the NZ Economy Explorer

A small learning project, built 9 Dec 2026 with Lean 4 (v4.36.0). It does two jobs:

1. **Proves three accounting identities once, for every possible set of numbers.**
2. **Checks the pages' real numbers** against their source files, with Lean's kernel doing the arithmetic. If a number on a page stops matching its source, `lake build` fails.

It does **not** prove the data is right, and it does not prove the explorer's projection model (see "What isn't proven").

## Re-run it

```
cd proofs
lake build                          # about 4 seconds from a clean state; needs Lean via elan
lake env lean Proofs/Axioms.lean    # optional: lists the axioms each key theorem relies on
python3 scripts/regenerate.py --build   # after a data refresh: re-reads the data, regenerates the checks, runs lake build, updates badge.json
node scripts/explorer_probe.js          # re-runs the explorer-model test described below
```

Install Lean once: `curl -sSf https://raw.githubusercontent.com/leanprover/elan/master/elan-init.sh | sh -s -- -y`.

`regenerate.py` downloads the Stats NZ balance-of-payments CSV from the URL recorded in `nz/data/current_account.json` (cached in `proofs/.cache/`, not committed; pass `--refresh` to force a re-download), reads the pages' own data out of `does-it-add-up/app.js` and `nz/data/*.json`, and writes `Proofs/Generated/*.lean`. The national-accounts, IMF and Comtrade inputs have no stable auto-download, so they live as small snapshots in `proofs/data/` (rebuilt from `/workspace/does-it-add-up/raw` when that folder exists). The IMF External Sector Report table (`data/esr_table_1_1.json`) was typed in by hand because the PDF refuses downloads. **A weekly routine should run `python3 proofs/scripts/regenerate.py --build` after each data refresh, then commit.** It rewrites `badge.json` (the date on the page badges) only when the build succeeds.

Each generated statement is computed twice, once in Python (to sort passes from documented exceptions) and once by Lean. If they ever disagree the build fails, which is the point.

## What is proven (`Proofs/Identities.lean`)

All of these hold for all integers, not just today's data.

- **Balance of payments adds to zero.** Current + capital + financial account + net errors and omissions = 0 (Stats NZ sign convention: financial account positive = net borrowing). Errors and omissions is unique, equals zero exactly when recorded financing covers the deficit, and a positive value means recorded financing falls short. The identity carries through to year-ended sums of any number of quarters.
- **S − I = CA, and private + government + foreign balances = 0.** Given only the GDP expenditure identity, the private balance plus the government balance equals the current account, and the foreign sector's balance is minus the current account. Corollary: a current-account deficit forces the private or government sector into deficit; there is no third place for it to go. If the government balance is fixed, the private balance moves one-for-one with the current account.
- **The world's current accounts sum to zero** if every transaction is recorded once, with the same value, by both sides. Real reports have measurement errors, and the sum of reported balances equals exactly the sum of those errors. So a nonzero world total is purely a measurement discrepancy: the page's "trade with Mars". Also: surpluses plus deficits equal the total, so the world discrepancy is surpluses minus the size of the deficits.

### What "by construction" means here
Net errors and omissions is the balancing item: it is *defined* to make the identity hold. So "the NZ books add up" is true by construction and is not evidence about data quality. The informative tests are cross-source (BoP vs national accounts, sector accounts, two countries' records of the same trade) and whether the page matches its sources.

## Data checks (`Proofs/Generated/`, report in `reports/data_checks.md`)

| Check | Result |
|---|---|
| ca+ka+fa+eo = 0 in every published BoP quarter (105 quarters, 2000Q2 to 2026Q2) | passes within NZ$1m rounding; exactly zero in 75 |
| NZ waterfall on the page (deficit, financing, residual, % of GDP) for 14 years to June 2013–2026 equals the Stats NZ CSV | all 14 match |
| NZ figures quoted in the page text (14.6bn, 3.2%, 14.8bn, 7.2bn, 7.6bn, 1.7%, three-year average 1.4%) | all round correctly |
| BoP vs national-accounts rest-of-world lending, years to June 2017–2026 | agree within NZ$2m, as the page says. Not independent: the national accounts take their rest-of-world figures from the BoP |
| Explorer current-account chart data vs Stats NZ series (46 quarters) | identical |
| World headline (US$2,512bn surpluses, US$1,872bn deficits, US$640bn gap) vs IMF ESR Table 1.1 | match; 2,512 − 1,872 = 640; 640 is 0.54% of world GDP, rounding to the ESR's 0.5% |
| All 47 world-map tiles (US$bn and % GDP) vs IMF WEO DataMapper 2025 | all match |
| 78 NZ trade-mirror rows (values and gaps) recomputed from UN Comtrade US$ values | all match |

### Inconsistencies and findings
1. **NZ sector balances do not sum to zero.** Stats NZ's institutional-sector net lending (six domestic sectors plus the rest of the world, experimental series) should sum to exactly zero by the identity. It does not: +NZ$1,274m (0.28% of GDP) for the year to June 2026; between −NZ$213m and +NZ$333m (up to 0.08% of GDP) for 2017–2025; and up to NZ$3.5bn in a single quarter. Sector accounts are experimental and Stats NZ may carry a statistical discrepancy elsewhere; I have not tested the cause. Proved in Lean as `sector_sums_nonzero`, with exact figures.
2. **Page caption mismatch (small).** The caption under the NZ waterfall says "the deficit here is the current + capital account" and then gives "calendar 2025: NZ$13.5bn". NZ$13.5bn is the current account alone (13,482m). Current + capital for calendar 2025 is NZ$13,895m, i.e. 13.9bn. The US$7.8bn it is compared with is the IMF current-account figure, so the NZ$13.5bn is the right comparison, but the sentence's definition is wrong. Wording fix suggested; I did not change the page text.
3. **Rounding in the waterfall (cosmetic).** In 9 of 14 years the three bars differ by NZ$1m or 2m (deficit − financing − residual ≠ 0) because Stats NZ rounds each quarter and the page adds rounded quarters. Invisible at NZ$0.1bn labels.
4. **IMF sources differ.** The page's US$640bn is from the IMF External Sector Report (July 2026). The IMF WEO DataMapper country entries for 2025 sum to US$619.8bn (surpluses 2,542.9, deficits −1,923.1, 194 countries). Different publication, vintage and coverage; I have not reconciled them.

Nothing else failed. Mirror gaps, map tiles and waterfall numbers all match their sources exactly (to the displayed rounding).

## What isn't proven

- **That the source statistics are right.** Lean checks that the page copied its source correctly and that identities hold, not that Stats NZ, the IMF or Comtrade are correct.
- **The explorer's projection model.** I read `nz/model.js` and ran it over a grid of 3,125 slider settings (`scripts/explorer_probe.js`, results in `reports/explorer_probe.json`). It does **not** enforce the identity, so there is nothing to prove:
  - It has no saving, investment, government-balance or foreign-financing variable, so "S − I = CA" cannot be written down in it.
  - Its current account follows `ca = ca_prev + caR·(caS − ca_prev) − mImp·X − mInv·XI + caT·tot`, separate from the debt and unemployment equations.
  - Two terms respect the expenditure identity: `−mImp·X` and `−mInv·XI` (spending not met by domestic output leaks into imports, and output rises by the remainder in the same step).
  - Two terms move the current account with no matching change in any modelled domestic balance: mean reversion `caR·(caS − ca)` and the terms-of-trade term `caT·tot`. Across the grid, a median of 52% (10th–90th percentile 23%–75%, maximum 95%) of the four-year movement in the current account comes from those two terms.
  - The page's "which path balances the identity" label is a threshold rule (debt up by 0.5pp, unemployment up by 0.2pp), not a balance. In 2,328 of 3,125 settings the deficit stays below −2% of GDP for four years, and in 1,389 of those the label says "Neither" path operates. Example: net migration −40,000, OCR 0.25%, productivity 2.5%, AI investment 2%, terms of trade −4%/yr gives CA −3.9% → −4.7% → … with debt/GDP falling and unemployment rising by 0.1pp a year.
  - I did not change the model. A faithful fix would add saving, investment and a fiscal balance so the current account is derived rather than assumed; Lean could then prove it holds for every slider setting.
- **Causes.** Why the NZ residual is positive, or why sector balances do not sum to zero, is not tested.

## What Lean adds over a spreadsheet (candidly)

- A spreadsheet can do every *number* check above (and 78 mirror rows or 105 quarters is not large). Lean's checking is slower to set up and not more accurate for those.
- What it adds: (1) identities proven **for all inputs**, not just the rows you have, including statements with quantifiers ("any country list", "any number of quarters") that no spreadsheet can express; (2) the claim "this follows from these assumptions" is machine-verified, and the file shows exactly which assumptions were used (`hy : y = c + i + g + x - m` and nothing else); (3) the checks are in the build, so a stale number on a page fails loudly; (4) it forces precision about sign conventions and rounding. The cost is that statements have to be written in exact integers.
- The proofs depend only on Lean's kernel plus the standard axioms `propext` and `Quot.sound` (and `Classical.choice` in some of the generated data checks). No `sorry`, no `native_decide`.

## Decisions

- **Mathlib: not used.** Everything is exact integer arithmetic (NZ$ millions or US$ millions), and `omega` plus kernel `decide` cover it. Mathlib would add several GB and minutes of build time for nothing here. It would be worth adding if the explorer model were rewritten in reals and needed `linarith`. Lean toolchain: v4.36.0 (about 3.1 GB on disk under `~/.elan`). Clean `lake build`: about 4 seconds.
- **Data in integers.** Percentages and rounded numbers are checked with `roundsTo x scale shown` (exact rational rounding), never floating point.

## Files

- `Proofs/Identities.lean`: the theorems above. `Proofs/Checks.lean`: rounding helpers and the sector-accounts structure.
- `Proofs/Generated/{NzBop,World,Mirror}.lean`: generated; do not edit by hand.
- `scripts/regenerate.py`, `scripts/explorer_probe.js`; `data/`: input snapshots; `reports/`: latest results.
- `badge.js` and `badge.json`: the "Proof-checked with Lean" badge on the two pages (JavaScript snippet loaded from `/proofs/badge.js`). Its GitHub links point to the `lean-proofs` branch; after merging, change `lean-proofs` to `main` in `badge.js`.
