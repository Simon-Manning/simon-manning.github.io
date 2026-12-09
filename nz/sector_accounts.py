#!/usr/bin/env python3
"""Build nz/data/sector_accounts.json for the explorer's sector-balance model (model v2).

Source: Stats NZ, National accounts (income, saving, assets, and liabilities): June 2026 quarter
(experimental quarterly institutional sector accounts + consolidated accounts), released 8 Oct 2026.
Input CSVs (Infoshare extract): nz_isa_jun2026.csv (sector accounts) and nz_cons_jun2026.csv (consolidated
accounts). Default location: /workspace/does-it-add-up/raw (override: python3 nz/sector_accounts.py <dir>).
Treasury PREFU 2026 fiscal path is typed in from the published document (see FISCAL below).
Nothing is estimated: every number is a published value or a sum/ratio of published values.

Sectors: households = households (5) + non-profit institutions serving households (4);
business = non-financial (1) + financial (2) business enterprises; government = central (31) + local (32).
Per sector, year-ended (4 quarters, actual):
  saving S = net saving B08N + consumption of fixed capital P051C + net capital transfers (D091 + D099)
  investment I = gross fixed capital formation P051G + inventories P052 + non-produced assets NP01 + NP02
  net lending B09 = S - I (checked against the published B09 within NZ$10m of rounding).
"""
import csv, collections, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
RAW = sys.argv[1] if len(sys.argv) > 1 else '/workspace/does-it-add-up/raw'
SECT = {'households': ['5', '4'], 'business': ['1', '2'], 'government': ['31', '32']}
FISCAL = {
    'source': 'The Treasury, Pre-election Economic and Fiscal Update 2026 (29 Sep 2026), OBEGALx, % of GDP, years ending 30 June',
    'url': 'https://www.treasury.govt.nz/sites/default/files/2026-09/prefu26.pdf',
    'obegalx_pct_gdp': [['2026', -1.9], ['2027', -1.4], ['2028', -0.2], ['2029', 0.8], ['2030', 1.4], ['2031', 2.0]],
    'note': '2026 is an estimate (unaudited actual); 2030 and 2031 are $8.1bn and $11.7bn (2.0% of GDP), shares as published in PREFU Table 2.1 / Westpac PREFU bulletin. Typed in by hand.'}

isa = collections.defaultdict(lambda: collections.defaultdict(dict))
for x in csv.DictReader(open(f'{RAW}/nz_isa_jun2026.csv', encoding='utf-8-sig')):
    if x['seasonality'] != 'A' or x['SNA_Account'] != 'Capital': continue
    try: isa[x['Transaction']][x['Sector']][x['period']] = float(x['value'])
    except ValueError: pass
cons = collections.defaultdict(dict)
for x in csv.DictReader(open(f'{RAW}/nz_cons_jun2026.csv', encoding='utf-8-sig')):
    if x['seasonality'] != 'A': continue
    try: cons[(x['SNA_Account'][-3:], x['Transaction'])][x['period']] = float(x['value'])
    except ValueError: pass
hh_cons = {}
for x in csv.DictReader(open(f'{RAW}/nz_isa_jun2026.csv', encoding='utf-8-sig')):
    if x['seasonality'] == 'A' and x['Transaction'] == 'P03' and x['Sector'] == '5' and x['SNA_Account'] == 'Income and Outlay':
        hh_cons[x['period']] = float(x['value'])

ps = sorted(isa['B09']['6'])
def q(t, s, p): return isa[t][s].get(p, 0.0)
def S(sec, p): return sum(q('B08N', s, p) + q('P051C', s, p) + q('D091', s, p) + q('D099', s, p) for s in SECT[sec])
def I(sec, p): return sum(q('P051G', s, p) + q('P052', s, p) + q('NP01', s, p) + q('NP02', s, p) for s in SECT[sec])
def B9(sec, p): return sum(q('B09', s, p) for s in SECT[sec])
series = collections.defaultdict(list); chk = 0
for i in range(3, len(ps)):
    w = ps[i-3:i+1]; p = ps[i]
    gdp = sum(cons[('1.1', 'B01GE')][x] for x in w)
    lab = f'{p[:4]}-{p[5:]}'
    for sec in SECT:
        s_, i_, b_ = sum(S(sec, x) for x in w), sum(I(sec, x) for x in w), sum(B9(sec, x) for x in w)
        chk = max(chk, abs((s_ - i_) - b_))
        series[f'{sec} net lending (% GDP)'].append([lab, round(100*b_/gdp, 3)])
        series[f'{sec} saving (% GDP)'].append([lab, round(100*s_/gdp, 3)])
        series[f'{sec} investment (% GDP)'].append([lab, round(100*i_/gdp, 3)])
    row = sum(isa['B09']['6'][x] for x in w)
    series['rest of world net lending to NZ (% GDP)'].append([lab, round(100*row/gdp, 3)])
    series['statistical discrepancy (% GDP)'].append([lab, round(100*sum(cons[('1.1', 'B98')][x] for x in w)/gdp, 3)])
assert chk <= 10, chk  # each of ~8 items x 4 quarters x 2 sectors is rounded to NZ$1m
w = ps[-4:]; gdp = sum(cons[('1.1', 'B01GE')][x] for x in w)
yr = lambda key: sum(cons[key][x] for x in w)
latest = dict(period=ps[-1], gdp_nzd_m=gdp,
    household_consumption_share=round(sum(hh_cons[x] for x in w)/gdp, 4),
    exports_share=round(yr(('1.1', 'P06'))/gdp, 4), imports_share=round(yr(('1.1', 'P07'))/gdp, 4),
    compensation_share=round(yr(('1.2', 'D01R'))/gdp, 4),
    max_abs_S_minus_I_vs_published_B09_nzd_m=chk)
out = dict(title='Sector saving, investment and net lending', unit='% of GDP, year ended (4 quarters, actual)', freq='quarterly (year ended)',
    source='Stats NZ, National accounts (income, saving, assets, and liabilities), experimental quarterly institutional sector accounts (SNEQ.SG05A* capital account by sector) and consolidated accounts (GDP SNEQ.SG03AB01GE00S900; statistical discrepancy B98)',
    release='National accounts (income, saving, assets, and liabilities): June 2026 quarter',
    release_url='https://datainfoplus.stats.govt.nz/item/nz.govt.stats/e241a887-d793-43d5-8f6a-b16f69ae00b7',
    release_date='2026-10-08', file_url='https://www.stats.govt.nz/large-datasets/csv-files-for-download/',
    series=dict(series), latest=latest, fiscal=FISCAL,
    note='Sector balances plus rest of world sum to Stats NZ\'s published statistical discrepancy (B98), not to zero. The model treats the latest current account as given and lets business saving absorb that discrepancy.')
json.dump(out, open(os.path.join(HERE, 'data', 'sector_accounts.json'), 'w'), indent=1)
print(json.dumps(latest, indent=1)); print({k: v[-1] for k, v in series.items()})
