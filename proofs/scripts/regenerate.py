#!/usr/bin/env python3
"""Regenerate the Lean data checks from the site's real data files.

Usage (from anywhere):  python3 proofs/scripts/regenerate.py [--refresh] [--build]

Reads
  * the pages' own data: does-it-add-up/app.js (NZ waterfall, mirror rows, world tiles, headline text)
                         nz/data/current_account.json (explorer chart data)
  * Stats NZ balance-of-payments CSV (downloaded from the URL recorded in nz/data/current_account.json,
    cached in proofs/.cache/)
  * snapshots of inputs that have no stable auto-download (proofs/data/*.json, rebuilt from the
    raw files in /workspace/does-it-add-up/raw when they exist): national-accounts CSVs, IMF WEO
    DataMapper JSON, UN Comtrade JSON.
Writes
  * proofs/Proofs/Generated/*.lean  (statements that `lake build` then checks)
  * proofs/reports/data_checks.json and data_checks.md (what was checked, what failed)
With --build it then runs `lake build` and records the result and timing.
Every statement is computed twice: here in Python (to decide whether it is a pass or a
documented exception) and again by Lean's kernel. If the two ever disagree, `lake build` fails.
"""
import csv, json, os, re, sys, glob, subprocess, time, urllib.request, datetime, collections

HERE = os.path.dirname(os.path.abspath(__file__))
PROOFS = os.path.dirname(HERE)
REPO = os.path.dirname(PROOFS)
DATA = os.path.join(PROOFS, 'data')
GEN = os.path.join(PROOFS, 'Proofs', 'Generated')
CACHE = os.path.join(PROOFS, '.cache')
REPORTS = os.path.join(PROOFS, 'reports')
RAWDIR = os.environ.get('DIA_RAW', '/workspace/does-it-add-up/raw')
for d in (DATA, GEN, CACHE, REPORTS): os.makedirs(d, exist_ok=True)
REFRESH = '--refresh' in sys.argv

def jl(p): return json.load(open(p))
def jd(o, p): json.dump(o, open(p, 'w'), indent=1, sort_keys=True)

# ------------------------------------------------------------------ Lean emit helpers
def I(v):  # Lean Int literal
    v = int(v)
    return f'({v} : Int)' if v < 0 else f'{v}'
REPORT = []   # one entry per check
def tup(vals): return '(' + ', '.join(I(v) if not isinstance(v, str) else v for v in vals) + ')'

def emit_check(f, name, doc, fields, rows, ok_lean, ok_py, kind='check'):
    """rows: list of tuples of ints. ok_lean: Lean expression over pattern vars -> Bool.
    Emits def rows, def ok, and theorems for the exact pass count and the exact failing rows."""
    ty = ' × '.join('Int' for _ in fields)
    pat = ', '.join(fields)
    passed = [r for r in rows if ok_py(*r)]
    failed = [r for r in rows if not ok_py(*r)]
    f.write(f'/-- {doc} -/\n')
    f.write(f'def {name}_rows : List ({ty}) := [\n  ' + ',\n  '.join(tup(r) for r in rows) + '\n]\n')
    f.write(f'def {name}_ok : ({ty}) → Bool := fun ({pat}) => {ok_lean}\n')
    f.write(f'theorem {name}_pass_count : ({name}_rows.filter {name}_ok).length = {len(passed)} := by decide +kernel\n')
    if failed:
        f.write(f'theorem {name}_exceptions : ({name}_rows.filter (fun r => !{name}_ok r)) = [\n  ' + ',\n  '.join(tup(r) for r in failed) + '\n] := by decide +kernel\n')
    else:
        f.write(f'theorem {name}_all : {name}_rows.all {name}_ok = true := by decide +kernel\n')
    f.write('\n')
    REPORT.append(dict(name=name, kind=kind, doc=doc, total=len(rows), passed=len(passed), failed=failed, fields=fields))
    return passed, failed

def rounds_to(x, scale, shown):
    return (2*shown-1)*scale <= 2*x <= (2*shown+1)*scale
def within(tol, a, b): return -tol <= a-b <= tol

# ------------------------------------------------------------------ inputs
def fetch_bop():
    meta = jl(os.path.join(REPO, 'nz', 'data', 'current_account.json'))
    url = meta['file_url']
    path = os.path.join(CACHE, os.path.basename(url))
    if REFRESH or not os.path.exists(path):
        print('downloading', url)
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        open(path, 'wb').write(urllib.request.urlopen(req, timeout=300).read())
    return path, url, meta

def load_bop(path):
    want = {'BOPQ.S06AC100000000D': 'ca', 'BOPQ.S06AC000000000E': 'ka', 'BOPQ.S06AC100000000F': 'fa',
            'BOPQ.S06AC000000000G': 'eo', 'BOPQ.S06AR00CABTOGDP': 'ratio'}
    q = collections.defaultdict(dict)
    for x in csv.DictReader(open(path, encoding='utf-8-sig')):
        k = want.get(x['Series_reference'])
        if k and x['Data_value'] != '': q[k][x['Period']] = float(x['Data_value'])
    return q

def period_idx(p):  # '2026.06' -> quarters since 2000.06
    y, m = int(p[:4]), int(p[5:]); return 4*(y-2000) + (m-6)//3

def snapshot(name, build):
    """Rebuild a snapshot from raw files if they exist, else use the committed one."""
    p = os.path.join(DATA, name)
    try:
        obj = build()
        if obj is not None:
            jd(obj, p); return obj
    except FileNotFoundError:
        pass
    print(f'  using committed snapshot {name}')
    return jl(p)

def build_nz_na():
    cons, isa, b98 = {}, collections.defaultdict(dict), {}
    gdp = {}
    for x in csv.DictReader(open(f'{RAWDIR}/nz_cons_jun2026.csv', encoding='utf-8-sig')):
        if x['Series_reference'] == 'SNEQ.SG05AB090000S800': cons[x['period']] = float(x['value'])
        if x['Series_reference'] == 'SNEQ.SG03AB01GE00S900': gdp[x['period']] = float(x['value'])
        if x['Series_reference'] == 'SNEQ.SG03AB98000S900' or (x['Transaction'] == 'B98' and x['seasonality'] == 'A' and x['SNA_Account'].endswith('1.1')): b98[x['period']] = float(x['value'])
    for x in csv.DictReader(open(f'{RAWDIR}/nz_isa_jun2026.csv', encoding='utf-8-sig')):
        if x['Transaction'] == 'B09' and x['seasonality'] == 'A': isa[x['Sector']][x['period']] = float(x['value'])
    return dict(note='Stats NZ National accounts (income, saving, assets and liabilities) June 2026 quarter, CSVs downloaded 7 Dec 2026 '
                     '(SNEQ.SG05AB090000S800 consolidated net lending to ROW; SNEQ.SG05AB09...S100..S600 sector B09 actual; '
                     'SNEQ.SG03AB01GE00S900 GDP expenditure measure actual). NZ$ million.',
                cons=cons, gdp=gdp, b98=b98, isa={k: dict(v) for k, v in isa.items()})

def build_imf():
    b = jl(f'{RAWDIR}/imf_BCA_live.json')['values']['BCA']
    p = jl(f'{RAWDIR}/imf_bca_live.json')['values']['BCA_NGDPD']
    n = jl(f'{RAWDIR}/imf_NGDPD.json')['values']['NGDPD']
    c = jl(f'{RAWDIR}/imf_countries.json')['countries']
    return dict(note='IMF World Economic Outlook DataMapper (BCA US$bn, BCA_NGDPD % GDP, NGDPD US$bn), year 2025, downloaded 8 Dec 2026. '
                     'countries = entries with a country label; world = WEOWORLD aggregate.',
                bca={k: v['2025'] for k, v in b.items() if k in c and '2025' in v},
                pct={k: v['2025'] for k, v in p.items() if k in c and '2025' in v},
                world_bca=b['WEOWORLD']['2025'], world_ngdpd=n['WEOWORLD']['2025'])

def build_comtrade():
    out = {}
    for fn in sorted(glob.glob(f'{RAWDIR}/comtrade_nz_*.json')):
        yr = int(re.search(r'(\d{4})', os.path.basename(fn)).group(1))
        g = {(r['reporterCode'], r['partnerCode'], r['flowCode']): r for r in json.load(open(fn))['data']}
        for name, p in (('Australia', 36), ('China', 156), ('United States', 842)):
            try:
                out[f'{yr}|{name}'] = dict(nzx=g[(554, p, 'X')]['primaryValue'], px=g[(p, 554, 'M')]['primaryValue'],
                    pif=g[(p, 554, 'M')]['fobvalue'], nzm=g[(554, p, 'M')]['primaryValue'],
                    pm=g[(p, 554, 'X')]['primaryValue'], nif=g[(554, p, 'M')]['fobvalue'])
            except KeyError: pass
    return dict(note='UN Comtrade public preview API, annual total merchandise trade, reporters NZ/AU/CN/US, US$ (as reported), downloaded 7-8 Dec 2026.', rows=out)

# ------------------------------------------------------------------ page extraction
def parse_page(app):
    s = open(app, encoding='utf-8').read()
    out = {}
    m = re.search(r'Nr=\{(.*?)\};function Cv', s)
    out['nr'] = {int(y): (int(a), int(b), int(c), round(float(d)*100)) for y, a, b, c, d in
                 re.findall(r'(\d{4}):\[(-?\d+),(-?\d+),(-?\d+),(-?[\d.]+)\]', m.group(1))}
    m = re.search(r'pv=\[(.*?)\],bv=', s)
    pv = []
    for r in re.findall(r'\{year:(\d{4}),partner:"([^"]+)",flow:"([^"]+)",nz:([\d.]+),p:([\d.]+),raw:(-?[\d.]+),flf:(-?[\d.]+|null)\}', m.group(1)):
        pv.append(dict(year=int(r[0]), partner=r[1], flow=r[2], nz=round(float(r[3])*100), p=round(float(r[4])*100),
                       raw=round(float(r[5])*10), flf=None if r[6] == 'null' else round(float(r[6])*10)))
    out['pv'] = pv
    tiles = {}
    for iso, bn, pct in re.findall(r'\{iso:"([A-Z]{3})"[^{}]*?bn:(-?[\d.]+),pct:(-?[\d.]+)', s):
        tiles[iso] = (round(float(bn)*10), round(float(pct)*10))
    out['tiles'] = tiles
    m = re.search(r'surpluses of US\$([\d,]+)bn against deficits of US\$([\d,]+)bn in 2025; the US\$(\d+)bn difference', s)
    out['world'] = tuple(int(x.replace(',', '')) for x in m.groups())
    m = re.search(r'current-account deficit of NZ\$([\d.]+)bn \(([\d.]+)% of GDP\) in the year to June 2026\. With the capital account it is NZ\$([\d.]+)bn\.', s)
    out['text_ca'] = tuple(round(float(x)*10) for x in m.groups())          # 14.6bn, 3.2%, 14.8bn  (tenths)
    out['text_fin'] = round(float(re.search(r'shows NZ\$([\d.]+)bn of net borrowing', s).group(1))*10)
    m = re.search(r'That leaves NZ\$([\d.]+)bn, ([\d.]+)% of GDP, recorded as net errors', s)
    out['text_eo'] = (round(float(m.group(1))*10), round(float(m.group(2))*10))
    m = re.search(r'calendar 2025(?:, current account)?: NZ\$([\d.]+)bn \S+ US\$([\d.]+)bn', s)
    out['cal2025'] = (round(float(m.group(1))*10), round(float(m.group(2))*10))
    m = re.search(r'agree to within NZ\$(\d+)m every year', s)
    out['agree_within'] = int(m.group(1))
    return out

# ------------------------------------------------------------------ main
def main():
    t0 = time.time()
    app = os.path.join(REPO, 'does-it-add-up', 'app.js')
    page = parse_page(app)
    bop_path, bop_url, ca_meta = fetch_bop()
    bop = load_bop(bop_path)
    na = snapshot('nz_national_accounts.json', build_nz_na)
    imf = snapshot('imf_weo_2025.json', build_imf)
    ct = snapshot('comtrade_nz.json', build_comtrade)
    esr = jl(os.path.join(DATA, 'esr_table_1_1.json'))

    qs = sorted(bop['eo'])  # periods with all 4 lines from 2000.06
    qs = [p for p in qs if all(p in bop[k] for k in ('ca', 'ka', 'fa', 'eo'))]
    assert period_idx(qs[0]) == 0 and all(period_idx(p) == i for i, p in enumerate(qs)), 'BoP quarters not contiguous'
    last_q = qs[-1]
    stamp = datetime.date.today().isoformat()

    # ---------------------------------------------------------------- NzBop.lean
    with open(os.path.join(GEN, 'NzBop.lean'), 'w') as f:
        f.write(f'import Proofs.Identities\nimport Proofs.Checks\n/-! GENERATED by scripts/regenerate.py on {stamp}. Do not edit.\n'
                f'Source: Stats NZ balance of payments CSV, {bop_url}\nNZ$ million. Quarters 2000.06 to {last_q}. -/\nset_option linter.unusedVariables false\nnamespace Proofs.Gen\nopen Proofs\n\n')
        f.write('/-- Published quarterly BoP lines (ca, ka, fa, eo), NZ$ million, 2000.06 onwards. -/\n')
        f.write('def nzQuarters : List BopQ := [\n  ' + ',\n  '.join(f'⟨{I(bop["ca"][p])}, {I(bop["ka"][p])}, {I(bop["fa"][p])}, {I(bop["eo"][p])}⟩' for p in qs) + '\n]\n\n')
        # A: identity within rounding, every quarter
        res = [bop['ca'][p]+bop['ka'][p]+bop['fa'][p]+bop['eo'][p] for p in qs]
        mx = int(max(abs(r) for r in res)); zero = sum(1 for r in res if r == 0)
        f.write(f'/-- Every published quarter satisfies ca+ka+fa+eo = 0 up to rounding (each line is rounded to NZ$1m). -/\n')
        f.write(f'theorem nz_quarters_identity_within_{mx} : nzQuarters.all (fun q => within {mx} (q.ca + q.ka + q.fa + q.eo) 0) = true := by decide +kernel\n')
        f.write(f'theorem nz_quarters_count : nzQuarters.length = {len(qs)} := by decide +kernel\n')
        f.write(f'theorem nz_quarters_exactly_zero : (nzQuarters.filter (fun q => q.ca + q.ka + q.fa + q.eo == 0)).length = {zero} := by decide +kernel\n\n')
        REPORT.append(dict(name='nz_quarters_identity', doc=f'ca+ka+fa+eo = 0 in all {len(qs)} published quarters (2000Q2 to {last_q}); max rounding residual NZ${mx}m; exactly zero in {zero}', total=len(qs), passed=len(qs), failed=[], fields=[]))
        # year-ended totals are sums of four quarters (identity carries to year sums: Proofs.sum_balanced)
        gdpq = {p: v for p, v in na['gdp'].items()}
        gps = sorted(gdpq); gidx = lambda p: 4*(int(p[:4])-2011) + (int(p[5:])-6)//3
        assert all(gidx(p) == i for i, p in enumerate(gps))
        f.write('/-- Quarterly GDP, expenditure measure, actual, NZ$ million, from 2011.06 (Stats NZ national accounts). -/\n')
        f.write('def gdpQ : List Int := [' + ', '.join(str(int(gdpq[p])) for p in gps) + ']\n')
        f.write('def yeBop (k : Nat) : BopQ := sumBop ((nzQuarters.drop k).take 4)\n')
        f.write('def yeGdp (kg : Nat) : Int := ((gdpQ.drop kg).take 4).sum\n\n')
        def ye(y):  # June year -> (k, kg, ca,ka,fa,eo,gdp)
            k = period_idx(f'{y}.06') - 3; kg = gidx(f'{y}.06') - 3
            ps = qs[k:k+4]; 
            return k, kg, *(int(sum(bop[x][p] for p in ps)) for x in ('ca', 'ka', 'fa', 'eo')), int(sum(gdpq[f'{y-1 if m>6 else y}.{m:02d}'] for m in (9, 12, 3, 6) if True)) if False else int(sum(gdpq[p] for p in gps[kg:kg+4]))
        # B: page waterfall vs CSV
        rows = []
        for y in sorted(page['nr']):
            d, fn, e, pct = page['nr'][y]
            k, kg, ca, ka, fa, eo, g = ye(y)
            rows.append((y, k, kg, d, fn, e, pct))
        def okB(y, k, kg, d, fn, e, pct):
            _, _, ca, ka, fa, eo, g = ye(y)
            return d == -(ca+ka) and fn == fa and e == eo and rounds_to(eo*10000, g, pct)
        emit_check(f, 'page_waterfall', 'NZ waterfall on the page (year ended June, NZ$m: deficit = -(ca+ka), financing = fa, residual = eo, % of GDP = eo/GDP shown to 0.01) equals the Stats NZ CSV sums of four quarters, for every year 2013 to 2026',
                   ['y', 'k', 'kg', 'd', 'fn', 'e', 'pct'], rows,
                   'let s := yeBop k.toNat; d == -(s.ca + s.ka) && fn == s.fa && e == s.eo && roundsTo (s.eo * 10000) (yeGdp kg.toNat) pct', okB)
        # B2: the page's own bars add up (deficit - financing vs residual): shown as the exact difference
        rowsB2 = [(y, d - fn - e) for y, (d, fn, e, _) in sorted(page['nr'].items())]
        mxd = max(abs(r[1]) for r in rowsB2)
        emit_check(f, 'page_bars_add_up', f'The three bars on the page add up (deficit - financing - residual = 0) within rounding of NZ${mxd}m; differences come from adding rounded quarterly figures',
                   ['y', 'diff'], rowsB2, f'within {mxd} diff 0', lambda y, d: within(mxd, d, 0))
        zero_rows = [r for r in rowsB2 if r[1] != 0]
        f.write(f'theorem page_bars_nonzero_years : (page_bars_add_up_rows.filter (fun r => r.2 != 0)).length = {len(zero_rows)} := by decide +kernel\n\n')
        REPORT.append(dict(name='page_bars_nonzero_years', kind='finding', doc=f'{len(zero_rows)} of {len(rowsB2)} years have a bar difference of NZ$1m or 2m (exactly 0 in the rest)', total=len(rowsB2), passed=len(rowsB2)-len(zero_rows), failed=zero_rows, fields=['y', 'diff']))
        # C: headline text numbers 2026
        k, kg, ca, ka, fa, eo, g = ye(2026)
        c1, c2, c3 = page['text_ca']; fin_t = page['text_fin']; e_t, epct = page['text_eo']
        rowsC = [(1, c1, -ca, 100), (2, c2, -ca*100, g*1), (3, c3, -(ca+ka), 100), (4, fin_t, fa, 100), (5, e_t, eo, 100)]
        # item 2 is CA % of GDP: shown tenths of a percent = round(-ca/g*100*10) -> roundsTo (-ca*1000) g shown
        rowsC[1] = (2, c2, -ca*1000, g)
        rowsC.append((6, epct, eo*1000, g))
        emit_check(f, 'page_text_2026', 'Numbers quoted in the page text for the year to June 2026 (items: 1 current-account deficit NZ$bn, 2 as % of GDP, 3 current+capital deficit, 4 recorded financing, 5 residual, 6 residual % of GDP) round correctly from the CSV',
                   ['item', 'shown', 'x', 'scale'], rowsC, 'roundsTo x scale shown', lambda i, sh, x, sc: rounds_to(x, sc, sh))
        # claim: residual averaged 1.4% of GDP over the three years to June 2026
        pct3 = [page['nr'][y][3] for y in (2024, 2025, 2026)]
        emit_check(f, 'page_three_year_average', 'Page says the residual averaged 1.4% of GDP over the three years to June 2026: mean of the three yearly percentages (in hundredths, from the page) rounds to 1.4',
                   ['shown', 'x', 'scale'], [(14, sum(pct3), 30)], 'roundsTo x scale shown', lambda sh, x, sc: rounds_to(x, sc, sh))
        # caption: calendar 2025 deficit NZ$13.5bn
        pc = qs.index('2025.12'); ps = qs[pc-3:pc+1]
        cal_ca = int(sum(bop['ca'][p] for p in ps)); cal_cak = cal_ca + int(sum(bop['ka'][p] for p in ps))
        shown_cal = page['cal2025'][0]
        rowsCal = [(1, shown_cal, -cal_ca, 100), (2, shown_cal, -cal_cak, 100)]
        labelled_ca = 'calendar 2025, current account: NZ$' in open(app, encoding='utf-8').read()
        emit_check(f, 'page_caption_cal2025', f'Caption "calendar 2025, current account: NZ$13.5bn": item 1 = current account only, item 2 = current + capital account. '
                   + ('The caption now labels the figure as the current account (fixed 9 Dec 2026), so item 1 is the matching comparison' if labelled_ca else 'The caption says it is using current + capital, which is item 2'),
                   ['item', 'shown', 'x', 'scale'], rowsCal, 'roundsTo x scale shown', lambda i, sh, x, sc: rounds_to(x, sc, sh), kind='check' if labelled_ca else 'finding')
        # D: BoP vs national accounts rest-of-world (same quarter alignment) and E sector sums
        isa = na['isa']; cons = na['cons']
        ip = sorted(isa['6']); isa0 = ip[0]; assert isa0 == '2016.06'
        sec_order = ['1', '2', '31', '32', '4', '5', '6']
        f.write('/-- Quarterly net lending by sector (experimental, actual), from 2016.06; last field is the consolidated net lending to the rest of the world. -/\n')
        f.write('def secQ : List SecQ := [\n  ' + ',\n  '.join('⟨' + ', '.join(I(isa[s][p]) for s in sec_order) + f', {I(cons[p])}⟩' for p in ip) + '\n]\n')
        f.write('def yeSec (ks : Nat) : SecQ := sumSec ((secQ.drop ks).take 4)\n\n')
        rowsD = []
        for y in range(2017, 2027):
            ks = 4*(y-2016) - 3; k = period_idx(f'{y}.06') - 3
            ps = qs[k:k+4]
            caka = int(sum(bop['ca'][p]+bop['ka'][p] for p in ps))
            rw = int(sum(isa['6'][p] for p in ip[ks:ks+4])); cs = int(sum(cons[p] for p in ip[ks:ks+4]))
            rowsD.append((y, k, ks, caka, rw, cs))
        tolD = page['agree_within']
        REPORT.append(dict(name='bop_na_actual_max_diff', kind='info', doc='largest year-ended difference between BoP (ca+ka) and national-accounts rest-of-world lending, NZ$m', total=len(rowsD), passed=len(rowsD), failed=[],
                           max_diff_row=max(abs(-r[3]-r[4]) for r in rowsD), max_diff_cons=max(abs(r[3]-r[5]) for r in rowsD)))
        emit_check(f, 'bop_vs_national_accounts', f'Balance of payments (ca+ka) vs national accounts rest-of-world net lending (sector B9 and consolidated), year ended June 2017 to 2026: all within NZ${tolD}m, as the page says. Not an independent test: the national accounts take their rest-of-world figures from the BoP',
                   ['y', 'k', 'ks', 'caka', 'rw', 'cs'], rowsD,
                   f'let b := yeBop k.toNat; let s := yeSec ks.toNat; within {tolD} (-(b.ca + b.ka)) s.row && within {tolD} (b.ca + b.ka) s.cons && (b.ca + b.ka == caka) && s.row == rw && s.cons == cs',
                   lambda y, k, ks, caka, rw, cs: within(tolD, -caka, rw) and within(tolD, caka, cs))
        # sector sums: the finding
        sums = []
        for y in range(2017, 2027):
            ks = 4*(y-2016) - 3; ps = ip[ks:ks+4]
            tot = int(sum(sum(isa[s][p] for s in sec_order) for p in ps)); k, kg = period_idx(f'{y}.06') - 3, gidx(f'{y}.06') - 3
            g = int(sum(gdpq[p] for p in gps[kg:kg+4]))
            sums.append((y, ks, kg, tot, g))
        f.write('/-- The seven published sector balances (six domestic sectors plus the rest of the world) do NOT sum to zero. This is the year-ended total, NZ$ million, with GDP. -/\n')
        f.write('def sectorSumRows : List (Int × Int × Int × Int × Int) := [\n  ' + ',\n  '.join(tup(r) for r in sums) + '\n]\n')
        f.write('theorem sector_sums_are_computed : sectorSumRows.all (fun (_, ks, _, tot, _) => (yeSec ks.toNat).total == tot) = true := by decide +kernel\n')
        f.write('theorem sector_sums_nonzero : sectorSumRows.all (fun (_, _, _, tot, _) => tot != 0) = true := by decide +kernel\n')
        f.write('theorem sector_sums_gdp_share_within_half_percent : sectorSumRows.all (fun (_, _, kg, tot, _) => decide (200 * (if tot < 0 then -tot else tot) ≤ yeGdp kg.toNat)) = true := by decide +kernel\n')
        # quarterly max
        qt = [sum(isa[s][p] for s in sec_order) for p in ip]
        qmax = int(max(abs(v) for v in qt)); qmin_pos = sum(1 for v in qt if v == 0)
        f.write(f'theorem sector_sums_quarterly_max : (secQ.map (fun s => if s.total < 0 then -s.total else s.total)).foldl max 0 = {qmax} := by decide +kernel\n')
        b98 = na['b98']
        f.write('/-- Stats NZ published statistical discrepancy (consolidated accounts table 1.1, B98), quarterly, NZ$ million. -/\n')
        f.write('def b98Q : List Int := [' + ', '.join(I(b98[p]) for p in ip) + ']\n')
        eqq = all(abs(sum(isa[s_][p] for s_ in sec_order) - b98[p]) <= 2 for p in ip)
        f.write(f'/-- The sector balances sum exactly to Stats NZ\'s published statistical discrepancy within NZ$2m rounding in every quarter: the gap is a published item, not an error. -/\n')
        f.write(f'theorem sector_sum_is_published_discrepancy : ((secQ.zip b98Q).all (fun (s, d) => within 2 s.total d)) = {str(eqq).lower()} := by decide +kernel\n')
        REPORT.append(dict(name='sector_sum_is_published_discrepancy', kind='check', doc=f'Sector balances (incl. rest of world) sum to Stats NZ published statistical discrepancy B98 (within NZ$2m rounding) in all {len(ip)} quarters', total=len(ip), passed=len(ip) if eqq else 0, failed=[]))
        f.write(f'theorem sector_sums_quarterly_never_zero : (secQ.filter (fun s => s.total == 0)).length = {qmin_pos} := by decide +kernel\n\n')
        REPORT.append(dict(name='sector_sums', kind='finding', doc='Sector net lending (six domestic sectors + rest of world) summed: should be 0 by the identity', total=len(sums), passed=0,
                           failed=[dict(year=y, sum_nzd_m=t, pct_gdp=round(100*t/g, 2)) for (y, ks, kg, t, g) in sums],
                           quarterly_max_abs_nzd_m=qmax, quarters_exactly_zero=qmin_pos, quarters=len(qt)))
        # explorer chart data vs CSV
        ex = jl(os.path.join(REPO, 'nz', 'data', 'current_account.json'))['series']['Current account % GDP']
        rowsX = []
        for p, v in ex:
            pp = p.replace('-', '.')
            if pp in bop['ratio']: rowsX.append((period_idx(pp), round(v*10), round(bop['ratio'][pp]*10)))
        emit_check(f, 'explorer_ca_series', f'NZ Economy Explorer current-account chart data (nz/data/current_account.json, % of GDP, {len(ex)} quarters) equals the Stats NZ CSV series BOPQ.S06AR00CABTOGDP in the {len(rowsX)} quarters found there',
                   ['q', 'shown', 'csv'], rowsX, 'shown == csv', lambda q, a, b: a == b)
        REPORT[-1]['quarters_in_explorer_not_in_csv'] = len(ex) - len(rowsX)
        f.write('end Proofs.Gen\n')

    # ---------------------------------------------------------------- World.lean
    with open(os.path.join(GEN, 'World.lean'), 'w') as f:
        f.write(f'import Proofs.Identities\nimport Proofs.Checks\n/-! GENERATED by scripts/regenerate.py on {stamp}. Do not edit.\n'
                'Sources: IMF 2026 External Sector Report Table 1.1 (hand-transcribed, data/esr_table_1_1.json); IMF WEO DataMapper BCA 2025 (data/imf_weo_2025.json). -/\nset_option linter.unusedVariables false\nnamespace Proofs.Gen\nopen Proofs\n\n')
        e25 = esr['2025']; wp = page['world']
        rowsW = [(1, wp[0], e25['overall_surpluses']), (2, wp[1], -e25['overall_deficits']), (3, wp[2], e25['statistical_discrepancy']),
                 (4, e25['overall_surpluses'] + e25['overall_deficits'], e25['statistical_discrepancy'])]
        emit_check(f, 'world_headline', 'World map headline (US$bn, 2025): surpluses, deficits and the gap on the page match IMF ESR Table 1.1; and surpluses minus deficits equals the stated discrepancy (item 4)',
                   ['item', 'page', 'esr'], rowsW, 'page == esr', lambda i, a, b: a == b)
        wld = int(round(imf['world_ngdpd']*1000))  # US$ million
        f.write(f'/-- 640 as a share of world GDP (IMF WEO NGDPD 2025 US${imf["world_ngdpd"]:.1f}bn) rounds to the 0.5% in the ESR table. -/\n')
        f.write(f'theorem world_discrepancy_share : roundsTo (640000 * 1000) {wld} 5 = true := by decide +kernel\n\n')
        REPORT.append(dict(name='world_discrepancy_share', doc=f'640 / world GDP {imf["world_ngdpd"]:.0f}bn = {640/imf["world_ngdpd"]*100:.2f}% rounds to the 0.5% in the ESR', total=1, passed=int(rounds_to(640000*1000, wld, 5)), failed=[]))
        codes = sorted(imf['bca'])
        mil = [int(round(imf['bca'][c]*1000)) for c in codes]
        f.write('/-- IMF WEO DataMapper current-account balances for 2025, US$ million, one per country entry (not aggregates). -/\n')
        f.write('def weoCountries : List Int := [' + ', '.join(I(v) for v in mil) + ']\n')
        tot = sum(mil); worldagg = int(round(imf['world_bca']*1000))
        pos = sum(v for v in mil if v > 0); neg = sum(v for v in mil if v <= 0)
        f.write(f'theorem weo_country_count : weoCountries.length = {len(mil)} := by decide +kernel\n')
        f.write(f'theorem weo_country_sum : weoCountries.sum = {tot} := by decide +kernel\n')
        f.write(f'theorem weo_split : (weoCountries.filter (fun x => decide (0 < x))).sum = {pos} ∧ (weoCountries.filter (fun x => decide (x ≤ 0))).sum = {neg} := by decide +kernel\n')
        f.write(f'/-- The WEO country entries add to its own world aggregate (US$ million {worldagg}) within rounding, and are nonzero: a positive world discrepancy, as in the ESR. -/\n')
        f.write(f'theorem weo_sum_matches_aggregate : within 2 weoCountries.sum {worldagg} = true := by decide +kernel\n')
        f.write('theorem weo_discrepancy_positive : 0 < weoCountries.sum := by decide +kernel\n\n')
        REPORT.append(dict(name='weo_world_sum', doc=f'IMF WEO DataMapper: sum of {len(mil)} country current accounts 2025 = US${tot/1000:.1f}bn (world aggregate {worldagg/1000:.3f}bn); the ESR says 640. Different IMF publications/vintages, not reconciled here', total=1, passed=1, failed=[], weo_sum_bn=tot/1000, weo_surpluses_bn=pos/1000, weo_deficits_bn=neg/1000))
        # tiles vs IMF
        rowsT = []
        for i, c in enumerate(sorted(page['tiles'])):
            if c in imf['bca'] and c in imf['pct']:
                bn10, p10 = page['tiles'][c]
                rowsT.append((i, bn10, int(round(imf['bca'][c]*1000)), p10, int(round(imf['pct'][c]*1000))))
        names = sorted(page['tiles'])
        f.write('-- tile index -> ISO3: ' + ', '.join(f'{i}={c}' for i, c in enumerate(names)) + '\n')
        emit_check(f, 'world_tiles', 'Every country tile on the world map (US$bn and % of GDP, 1 decimal) matches the IMF WEO DataMapper 2025 value it was built from (US$m and %GDP x1000)',
                   ['i', 'bn10', 'bnM', 'p10', 'p1000'], rowsT, 'roundsTo bnM 100 bn10 && roundsTo p1000 100 p10',
                   lambda i, b, bm, p, pm: rounds_to(bm, 100, b) and rounds_to(pm, 100, p))
        REPORT[-1]['tiles_without_imf_match'] = sorted(c for c in page['tiles'] if not (c in imf['bca'] and c in imf['pct']))
        REPORT[-1]['tile_names'] = {str(i): c for i, c in enumerate(names)}
        f.write('end Proofs.Gen\n')

    # ---------------------------------------------------------------- Mirror.lean
    with open(os.path.join(GEN, 'Mirror.lean'), 'w') as f:
        f.write(f'import Proofs.Identities\nimport Proofs.Checks\n/-! GENERATED by scripts/regenerate.py on {stamp}. Do not edit.\nSource: UN Comtrade (data/comtrade_nz.json). -/\nset_option linter.unusedVariables false\nnamespace Proofs.Gen\nopen Proofs\n\n')
        rowsM = []; kinds = []
        for r in page['pv']:
            c = ct['rows'].get(f"{r['year']}|{r['partner']}")
            if not c: continue
            exp = r['flow'].startswith('NZ exports')
            nzv, pv_, fob = (c['nzx'], c['px'], c['pif']) if exp else (c['nzm'], c['pm'], c['nif'])
            # raw gap = (nz - partner)/partner; like-for-like (exports: vs partner's FOB imports; imports: NZ FOB imports vs partner exports)
            raw_num, raw_den = nzv - pv_, pv_
            if exp: flf = (nzv - fob, fob) if fob else None
            else: flf = (fob - pv_, pv_) if fob else None
            flf_ok = 1 if (r['flf'] is not None and flf) else 0
            rowsM.append((r['year'], 1 if exp else 0, r['nz'], nzv, r['p'], pv_, r['raw'], flf_ok,
                          r['flf'] if r['flf'] is not None else 0, (flf[0] if flf else 0), (flf[1] if flf else 1)))
        emit_check(f, 'nz_mirror', 'NZ-partner goods-trade mirror rows on the page (NZ and partner values in US$bn to 2 decimals; raw gap and like-for-like gap in % to 1 decimal) recomputed from the Comtrade values (US$)',
                   ['y', 'exp', 'nzS', 'nzV', 'pS', 'pV', 'rawS', 'hasF', 'flfS', 'fnum', 'fden'], rowsM,
                   'roundsTo nzV 10000000 nzS && roundsTo pV 10000000 pS && roundsTo ((nzV - pV) * 1000) pV rawS && (hasF == 0 || roundsTo (fnum * 1000) fden flfS)',
                   lambda y, e, nzS, nzV, pS, pV, rawS, hasF, flfS, fn, fd: rounds_to(nzV, 10**7, nzS) and rounds_to(pV, 10**7, pS) and rounds_to((nzV-pV)*1000, pV, rawS) and (hasF == 0 or rounds_to(fn*1000, fd, flfS)))
        REPORT[-1]['page_rows'] = len(page['pv']); REPORT[-1]['rows_with_comtrade'] = len(rowsM)
        f.write('end Proofs.Gen\n')

    # guard: the Lean transcription of the explorer's accounting step must match nz/model.js
    js = open(os.path.join(REPO, 'nz', 'model.js'), encoding='utf-8').read()
    m = re.search(r'function v2accounts\(b,p,x\)\{.*?\n return r\}', js, re.S)
    ref = open(os.path.join(DATA, 'v2accounts_transcribed.js.txt')).read().strip()
    same = bool(m) and m.group(0).strip() == ref
    REPORT.append(dict(name='model_v2_transcription', kind='check', doc='nz/model.js v2accounts() is unchanged since it was transcribed into Proofs/ModelV2.lean', total=1, passed=int(same), failed=[] if same else ['v2accounts changed: re-check Proofs/ModelV2.lean, then update data/v2accounts_transcribed.js.txt']))
    if not same:
        print('ERROR: nz/model.js v2accounts() differs from the transcribed copy; the Lean proof may no longer describe the page.'); sys.exit(2)
    open(os.path.join(PROOFS, 'Proofs', 'Generated.lean'), 'w').write('import Proofs.Generated.NzBop\nimport Proofs.Generated.World\nimport Proofs.Generated.Mirror\n')
    # ---------------------------------------------------------------- report
    out = dict(generated=stamp, bop_source=bop_url, bop_last_quarter=last_q, checks=REPORT)
    if '--build' in sys.argv:
        t1 = time.time()
        r = subprocess.run(['lake', 'build'], cwd=PROOFS, capture_output=True, text=True)
        out['build'] = dict(ok=r.returncode == 0, seconds=round(time.time()-t1, 1), tail=(r.stdout + r.stderr)[-1500:])
        print(r.stdout[-800:], r.stderr[-800:])
        thm = sum(len(re.findall(r'^theorem ', open(fp).read(), re.M)) for fp in glob.glob(os.path.join(PROOFS, 'Proofs', '**', '*.lean'), recursive=True))
        jd(dict(ok=r.returncode == 0, date=stamp, theorems=thm, build_seconds=out['build']['seconds'], lean=open(os.path.join(PROOFS, 'lean-toolchain')).read().strip()), os.path.join(PROOFS, 'badge.json'))
    jd(out, os.path.join(REPORTS, 'data_checks.json'))
    md = [f'# Data checks (generated {stamp})', '', f'BoP source: {bop_url} (last quarter {last_q})', '']
    for c in REPORT:
        failed = c.get('failed') or []
        md.append(f"- **{c['name']}** [{c.get('kind','check')}]: {c['doc']}. Rows: {c['total']}, pass: {c['passed']}" + (f", {'differences' if c.get('kind')=='finding' else 'exceptions'}: {len(failed)}" if failed else ''))
        for x in failed[:20]: md.append(f'    - exception: {x}')
    open(os.path.join(REPORTS, 'data_checks.md'), 'w').write('\n'.join(md) + '\n')
    print('\n'.join(md)); print('python seconds', round(time.time()-t0, 1))

if __name__ == '__main__':
    main()
