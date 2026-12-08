# Proof-checked layer for "Does it add up?" and the NZ Economy Explorer

A small learning project, built 9 Dec 2026 with Lean 4 (v4.36.0). It does two jobs:

1. **Proves three accounting identities once, for every possible set of numbers.**
2. **Checks the pages' real numbers** against their source files, with Lean's kernel doing the arithmetic. If a number on a page stops matching its source, `lake build` fails.

It does **not** prove the data is right. On the `explorer-model-v2` branch it also proves that the explorer's rebuilt scenario model (v2) is consistent with the national-accounts identities for every slider setting (see "Explorer model v2"). It does not prove the model's behavioural assumptions are right.

## Re-run it

```
cd proofs
lake build                          # about 4 seconds from a clean state; needs Lean via elan
lake env lean Proofs/Axioms.lean    # optional: lists the axioms each key theorem relies on
python3 scripts/regenerate.py --build   # after a data refresh: re-reads the data, regenerates the checks, runs lake build, updates badge.json
node scripts/explorer_probe.js          # re-runs the explorer-model grid checks (v1 and v2) described below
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
1. **NZ sector balances do not sum to zero.** Stats NZ's institutional-sector net lending (six domestic sectors plus the rest of the world, experimental series) should sum to exactly zero by the identity. It does not: +NZ$1,274m (0.28% of GDP) for the year to June 2026; between −NZ$213m and +NZ$333m (up to 0.08% of GDP) for 2017–2025; and up to NZ$3.5bn in a single quarter. **Explained (added on `explorer-model-v2`):** the gap is Stats NZ's own published statistical discrepancy (consolidated accounts table 1.1, transaction B98): the sector totals match it within NZ$2m rounding in all 41 quarters (`sector_sum_is_published_discrepancy`). So it is a stated item, not an error. Proved in Lean as `sector_sums_nonzero`, with exact figures.
2. **Page caption mismatch (small).** The caption under the NZ waterfall says "the deficit here is the current + capital account" and then gives "calendar 2025: NZ$13.5bn". NZ$13.5bn is the current account alone (13,482m). Current + capital for calendar 2025 is NZ$13,895m, i.e. 13.9bn. The US$7.8bn it is compared with is the IMF current-account figure, so the NZ$13.5bn is the right comparison, but the sentence's definition is wrong. Wording fix suggested; I did not change the page text.
3. **Rounding in the waterfall (cosmetic).** In 9 of 14 years the three bars differ by NZ$1m or 2m (deficit − financing − residual ≠ 0) because Stats NZ rounds each quarter and the page adds rounded quarters. Invisible at NZ$0.1bn labels.
4. **IMF sources differ.** The page's US$640bn is from the IMF External Sector Report (July 2026). The IMF WEO DataMapper country entries for 2025 sum to US$619.8bn (surpluses 2,542.9, deficits −1,923.1, 194 countries). Different publication, vintage and coverage; I have not reconciled them.

Nothing else failed. Mirror gaps, map tiles and waterfall numbers all match their sources exactly (to the displayed rounding).

## Explorer model v2 (branch `explorer-model-v2`)

### What changed
The scenario model now builds the current account from the sectors instead of assuming it:

**CA = (household saving − household investment) + (business saving − business investment) + (government saving − government investment)**

All of these are % of GDP. Each year the sliders produce spending and income changes. Each change is booked to a sector's saving or investment, and the current account is their sum. The mean-reversion term (`caR`) and the direct terms-of-trade term (`caT`) are gone. The terms of trade and the NZD now act only through income and saving:
- **Terms of trade.** A 1% rise lifts national income by the goods-export share, 18.1% of GDP. Half is spent, with the usual import share, and the rest is saved. The gain is split between government (via tax), households and business.
- **NZD.** A fall lifts exporters' NZ$ income (business and household saving). It also raises households' import bill by about 24.5% of consumption × the price rise, less expenditure switching, which lowers household saving.
- **Migration** splits into residential investment and household consumption. **The OCR** works through mortgage payments, household consumption and mortgage debt, as in v1. **AI/automation investment** is business investment with its own import share.
- **Fiscal policy.** The government balance follows Treasury's PREFU 2026 OBEGALx path. A new slider adds tightening or loosening on top, in pp of GDP per year.
- The "which path" label is replaced by **"Largest borrower"**: the sector with the most negative balance, or "Surplus". "Neither" can no longer occur. The table shows households, business and government balances for each scenario year. A new chart plots the history (2017–26) and projections of the three sector balances against the current account.

### Variables and sources
| Variable | Value | Source |
|---|---|---|
| Household, business and government saving and investment (starting levels, % GDP) | households S 4.78, I 4.76; business S 14.29, I 13.07; government S 0.84, I 5.04 (year to June 2026) | Stats NZ, Institutional sector accounts and consolidated accounts, June 2026 quarter (released 8 Oct 2026). Saving = B8N + capital transfers + depreciation (P51C); investment = GFCF + inventories + non-produced assets. Checked against published net lending (B9) to within NZ$10m. Built by `nz/sector_accounts.py` into `nz/data/sector_accounts.json` |
| Rest-of-world lending to NZ, statistical discrepancy | 3.23%, 0.28% of GDP | same |
| Fiscal path | OBEGALx −1.9, −1.4, −0.2, 0.8, 1.4, 2.0% of GDP (2026–31) | Treasury PREFU 2026 (typed in by hand from the PDF) |
| Tax share of extra income, `tau` | 0.30 | Core Crown tax 28.0% of GDP in 2024/25 (PREFU 2026 Table 2.1) plus rates. *Assumption: marginal = average* |
| Goods exports, `xT` | 18.1% GDP | Stats NZ GDP, year ended March 2026 |
| Exports / household consumption | 26.6% / 55.3% of GDP | Stats NZ consolidated accounts, year ended June 2026 |
| Imported share of consumption, `shM` | 0.245 | *Working figure (24–25%), not matched to a published input-output table: assumption* |
| Households' share of extra income, `hs` | 0.55 | Compensation of employees is 42.8% of GDP, plus self-employed income. *Assumption* |
| Spend share of ToT gain `muT` 0.5; NZD pass-through to exporters `ptx` 0.8; expenditure switching `eta` 0.5; residential share of migration demand `rRes` 0.5 | | *Assumptions*, labelled "low" confidence on the page with reasoning |
| Mortgage rates, debt, unemployment, Okun, NZD, productivity | unchanged from v1 | RBNZ, Stats NZ, as before |

The starting business saving is the residual that makes the model's current account equal the latest published current account (the chart series). It therefore also absorbs Stats NZ's statistical discrepancy and the small capital account. Proved as `calibration`.

### What is proven (`Proofs/ModelV2.lean`, exact rationals, every input)
The accounting step of the model is transcribed from `v2accounts()` in `nz/model.js`. The behavioural part is left completely arbitrary: whatever the sliders and elasticities produce, these hold:
- `sectors_sum_zero`: households + business + government + rest of world = 0.
- `ca_eq_S_minus_I`, `ca_eq_national_S_minus_I`: CA = private (S − I) + government (S − I) = national saving − investment.
- `ca_eq_trade`: the sector-sum current account equals the trade-and-income current account (starting CA + income gains from abroad − import content of extra spending − extra import bill) exactly. Every movement in the current account has a matching movement in some sector's saving or investment. Nothing leaks.
- `ca_change_is_sector_changes`, `calibration`, `no_shock`.
- `label_sound`, `model_label_sound`: whenever the current account is in deficit, the sector named "Largest borrower" really has a negative balance.

**Grid check (kept):** `scripts/explorer_probe.js` runs the page's own JavaScript over 15,625 slider settings × 6 years. Results: max |CA − trade route| 1.0e-14, sector sum exactly 0, max |CA − (S − I)| 3.6e-15. The labelled sector is never a non-borrower in a deficit year, and there are no "Neither" labels. Label counts: Government 43,335, Business 25,321, Households 22,518, Surplus 2,576 (out of 93,750 scenario-years).

**Link between the proof and the page.** The proof is about the transcription. `regenerate.py` fails if `v2accounts()` in `nz/model.js` differs from `data/v2accounts_transcribed.js.txt`, and the grid check tests the real JavaScript.

### How the scenarios behave now (v1 → v2)
- **Page defaults** (ToT +2.5%/yr): 2030 CA −2.2% (v1) → −2.0% (v2). v2 splits it as households −1.1, business +0.5, government −1.4. Fiscal consolidation (Treasury's path) improves the government balance by 2.8pp, households borrow more (balance −1.2pp, mortgage debt/GDP +3.3pp vs +1.8pp in v1), and unemployment rises 0.4pp vs 0.0pp in v1 (fiscal tightening lowers demand).
- **Terms of trade has a smaller effect**, because only the income channel remains. At ToT −8%/yr, the year-6 CA is −8.6% (v1) vs −5.7% (v2). At +8%/yr it is +1.2% vs +0.1%. At 0 it is −3.7% vs −2.8%.
- **The old "Neither" example** (migration −40,000, OCR 0.25%, productivity 2.5%, AI 2%, ToT −4%/yr): 2030 CA −5.9% (v1) → −3.1% (v2). The table now says the government is the largest borrower, with households −1.1 and business +0.1. Unemployment is +0.8pp.
- **No built-in pull back to −3.5%.** v1's mean reversion produced about half of its current-account movement. In v2 a deficit narrows only if some sector saves more.
- **NZD self-correction is weaker**: about +0.17pp of CA per 1% depreciation, through exporters' income less a higher import bill.
- **Fiscal slider**: +1pp/yr extra tightening takes the 2030 CA from −2.0% to −0.7%. −1pp/yr (loosening) takes it to −3.0%.

### ROLLBACK
- **On the page:** `/nz/?model=v1` runs the old model unchanged (`modelV1()`), with its old table and labels. A link at the bottom of the scenario table goes there.
- **Before merge:** close the PR or delete the `explorer-model-v2` branch. `main` is untouched.
- **After merge:** `git revert <merge commit>` restores the old page. For a partial rollback, set the default model to v1 by changing the end of the `MV` line at the top of `nz/model.js` from `?1:2` to `?1:1`.
- New files only: `nz/sector_accounts.py`, `nz/data/sector_accounts.json`, `proofs/Proofs/ModelV2.lean`, `proofs/data/v2accounts_transcribed.js.txt`. No files were deleted.

## What isn't proven

- **That the source statistics are right.** Lean checks that the page copied its source correctly and that identities hold, not that Stats NZ, the IMF or Comtrade are correct.
- **The old explorer model (v1)** does **not** enforce the identity. I ran it over 3,125 slider settings (`scripts/explorer_probe.js`, results in `reports/explorer_probe.json`). Its current account follows `ca = ca_prev + caR·(caS − ca_prev) − mImp·X − mInv·XI + caT·tot`, with no saving, investment or government balance. A median of 52% (10th–90th percentile 23%–75%, maximum 95%) of its four-year current-account movement comes from the mean-reversion and terms-of-trade terms, which have no matching domestic variable. In 2,328 settings the deficit stays below −2% of GDP for four years. In 1,389 of those, the label says "Neither" path operates. v1 is kept unchanged as `modelV1()` in `nz/model.js` and can be viewed at `/nz/?model=v1`.
- **The v2 behavioural assumptions** (see below): how much of an income gain is spent, the NZD reaction, Okun's law and so on. Lean proves the accounts add up whatever those numbers are. It does not prove they are right.
- **Causes.** Why the BoP residual is positive, and what lies behind Stats NZ's statistical discrepancy, are not tested.

## What Lean adds over a spreadsheet (candidly)

- A spreadsheet can do every *number* check above (and 78 mirror rows or 105 quarters is not large). Lean's checking is slower to set up and not more accurate for those.
- What it adds: (1) identities proven **for all inputs**, not just the rows you have, including statements with quantifiers ("any country list", "any number of quarters") that no spreadsheet can express; (2) the claim "this follows from these assumptions" is machine-verified, and the file shows exactly which assumptions were used (`hy : y = c + i + g + x - m` and nothing else); (3) the checks are in the build, so a stale number on a page fails loudly; (4) it forces precision about sign conventions and rounding. The cost is that statements have to be written in exact integers.
- The proofs depend only on Lean's kernel plus the standard axioms `propext` and `Quot.sound` (and `Classical.choice` in some of the generated data checks). No `sorry`, no `native_decide`.

## Decisions

- **Mathlib: not used.** Everything is exact integer arithmetic (NZ$ millions or US$ millions), and `omega` plus kernel `decide` cover it. Mathlib would add several GB and minutes of build time for nothing here. The v2 model proofs use exact rationals (core `Rat`) and core Lean's `grind` tactic, so Mathlib is still not needed. Lean toolchain: v4.36.0 (about 3.1 GB on disk under `~/.elan`). Clean `lake build`: about 4–5 seconds.
- **Data in integers.** Percentages and rounded numbers are checked with `roundsTo x scale shown` (exact rational rounding), never floating point.

## Files

- `Proofs/Identities.lean`: the theorems above. `Proofs/ModelV2.lean`: the explorer model v2 proofs. `Proofs/Checks.lean`: rounding helpers and the sector-accounts structure.
- `Proofs/Generated/{NzBop,World,Mirror}.lean`: generated; do not edit by hand.
- `scripts/regenerate.py`, `scripts/explorer_probe.js`; `data/`: input snapshots; `reports/`: latest results.
- `badge.js` and `badge.json`: the "Proof-checked with Lean" badge on the two pages (JavaScript snippet loaded from `/proofs/badge.js`). Its GitHub links point to the `explorer-model-v2` branch; after merging, change `explorer-model-v2` to `main` in `badge.js`.
- `data/v2accounts_transcribed.js.txt`: a copy of `v2accounts()` from `nz/model.js` as it was when transcribed into `ModelV2.lean`. `regenerate.py` fails if the page's function changes, so the proof cannot silently drift from the page.
- `nz/sector_accounts.py` (outside this folder) builds `nz/data/sector_accounts.json` from the Stats NZ sector accounts.
