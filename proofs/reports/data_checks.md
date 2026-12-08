# Data checks (generated 2026-12-09)

BoP source: https://www.stats.govt.nz/assets/Uploads/Balance-of-payments/Balance-of-payments-and-international-investment-position-June-2026-quarter/Download-data/balance-of-payments-and-international-investment-position-june-2026-quarter.csv (last quarter 2026.06)

- **nz_quarters_identity** [check]: ca+ka+fa+eo = 0 in all 105 published quarters (2000Q2 to 2026.06); max rounding residual NZ$1m; exactly zero in 75. Rows: 105, pass: 105
- **page_waterfall** [check]: NZ waterfall on the page (year ended June, NZ$m: deficit = -(ca+ka), financing = fa, residual = eo, % of GDP = eo/GDP shown to 0.01) equals the Stats NZ CSV sums of four quarters, for every year 2013 to 2026. Rows: 14, pass: 14
- **page_bars_add_up** [check]: The three bars on the page add up (deficit - financing - residual = 0) within rounding of NZ$2m; differences come from adding rounded quarterly figures. Rows: 14, pass: 14
- **page_bars_nonzero_years** [finding]: 9 of 14 years have a bar difference of NZ$1m or 2m (exactly 0 in the rest). Rows: 14, pass: 5, differences: 9
    - exception: (2014, -1)
    - exception: (2017, 1)
    - exception: (2019, 1)
    - exception: (2020, 2)
    - exception: (2021, -1)
    - exception: (2023, -2)
    - exception: (2024, -1)
    - exception: (2025, -1)
    - exception: (2026, 1)
- **page_text_2026** [check]: Numbers quoted in the page text for the year to June 2026 (items: 1 current-account deficit NZ$bn, 2 as % of GDP, 3 current+capital deficit, 4 recorded financing, 5 residual, 6 residual % of GDP) round correctly from the CSV. Rows: 6, pass: 6
- **page_three_year_average** [check]: Page says the residual averaged 1.4% of GDP over the three years to June 2026: mean of the three yearly percentages (in hundredths, from the page) rounds to 1.4. Rows: 1, pass: 1
- **page_caption_cal2025** [finding]: Caption "calendar 2025: NZ$13.5bn": item 1 = current account only, item 2 = current + capital account (the measure the caption says it is using). Rows: 2, pass: 1, differences: 1
    - exception: (2, 135, 13895, 100)
- **bop_na_actual_max_diff** [info]: largest year-ended difference between BoP (ca+ka) and national-accounts rest-of-world lending, NZ$m. Rows: 10, pass: 10
- **bop_vs_national_accounts** [check]: Balance of payments (ca+ka) vs national accounts rest-of-world net lending (sector B9 and consolidated), year ended June 2017 to 2026: all within NZ$2m, as the page says. Not an independent test: the national accounts take their rest-of-world figures from the BoP. Rows: 10, pass: 10
- **sector_sums** [finding]: Sector net lending (six domestic sectors + rest of world) summed: should be 0 by the identity. Rows: 10, pass: 0, differences: 10
    - exception: {'year': 2017, 'sum_nzd_m': 171, 'pct_gdp': 0.06}
    - exception: {'year': 2018, 'sum_nzd_m': 203, 'pct_gdp': 0.07}
    - exception: {'year': 2019, 'sum_nzd_m': 216, 'pct_gdp': 0.07}
    - exception: {'year': 2020, 'sum_nzd_m': 200, 'pct_gdp': 0.06}
    - exception: {'year': 2021, 'sum_nzd_m': 9, 'pct_gdp': 0.0}
    - exception: {'year': 2022, 'sum_nzd_m': 168, 'pct_gdp': 0.05}
    - exception: {'year': 2023, 'sum_nzd_m': -213, 'pct_gdp': -0.05}
    - exception: {'year': 2024, 'sum_nzd_m': -76, 'pct_gdp': -0.02}
    - exception: {'year': 2025, 'sum_nzd_m': 333, 'pct_gdp': 0.08}
    - exception: {'year': 2026, 'sum_nzd_m': 1274, 'pct_gdp': 0.28}
- **explorer_ca_series** [check]: NZ Economy Explorer current-account chart data (nz/data/current_account.json, % of GDP, 46 quarters) equals the Stats NZ CSV series BOPQ.S06AR00CABTOGDP in the 46 quarters found there. Rows: 46, pass: 46
- **world_headline** [check]: World map headline (US$bn, 2025): surpluses, deficits and the gap on the page match IMF ESR Table 1.1; and surpluses minus deficits equals the stated discrepancy (item 4). Rows: 4, pass: 4
- **world_discrepancy_share** [check]: 640 / world GDP 118485bn = 0.54% rounds to the 0.5% in the ESR. Rows: 1, pass: 1
- **weo_world_sum** [check]: IMF WEO DataMapper: sum of 194 country current accounts 2025 = US$619.8bn (world aggregate 619.803bn); the ESR says 640. Different IMF publications/vintages, not reconciled here. Rows: 1, pass: 1
- **world_tiles** [check]: Every country tile on the world map (US$bn and % of GDP, 1 decimal) matches the IMF WEO DataMapper 2025 value it was built from (US$m and %GDP x1000). Rows: 47, pass: 47
- **nz_mirror** [check]: NZ-partner goods-trade mirror rows on the page (NZ and partner values in US$bn to 2 decimals; raw gap and like-for-like gap in % to 1 decimal) recomputed from the Comtrade values (US$). Rows: 78, pass: 78
