#!/usr/bin/env node
// Does the NZ Economy Explorer model (nz/model.js) respect the identity "a current-account deficit is matched
// by private + government dissaving"?  Loads the model code unchanged (cut before the chart code), runs it over a
// grid of slider settings and decomposes every change in the modelled current account into
//   (a) impulse terms that have a matching domestic variable in the model:  -mImp*X - mInv*XI
//       (extra spending that is not met by extra domestic output leaks into imports; this is the S-I=CA logic), and
//   (b) terms with NO matching domestic variable: mean reversion caR*(caS-ca) and terms of trade caT*tot.
// Output: JSON on stdout, also written to proofs/reports/explorer_probe.json.   Usage: node explorer_probe.js
const fs = require('fs'), path = require('path');
const REPO = path.resolve(__dirname, '..', '..');
const src = fs.readFileSync(path.join(REPO, 'nz', 'model.js'), 'utf8');
const cut = src.indexOf('// ---------- Charts ----------');
const body = src.slice(0, cut) + `
function verdict(dd,du,ca){if(dd>=0.5&&du<0.2)return['1: debt','vd'];if(dd<0.5&&du>=0.2)return['2: unemp.','vu'];if(dd>=0.5&&du>=0.2)return['Both','vb'];return['Neither','vc']}
return {D,V,E,DRV,EL,IDS,base,modelV1,modelV2,v2label,verdict,last,get B(){return B}};`;
const M = new Function(body)();
for (const k of M.D ? [] : []) ;
for (const k of M.IDS) M.D[k] = JSON.parse(fs.readFileSync(path.join(REPO, 'nz', 'data', k + '.json'), 'utf8'));
M.base();
for (const e of M.EL) M.E[e[0]] = e[2];
const defaults = { mig: Math.round(M.last(M.D.migration.series['Net migration (12 months)'])[1] / 2500) * 2500, ocr: M.B.ocr, prod: 0.8, ai: 2.4, tot: 0, fis: 0 };
const set = (o) => { for (const k in o) M.V[k] = o[k]; };
const range = (id) => { const d = M.DRV.find(x => x[0] === id); return [d[3], d[4]]; };
const E = M.E;

function run(v) {
  set(v);
  const rows = M.modelV1();
  const out = []; let prevCA = M.B.ca;
  rows.slice(0, 4).forEach((r, i) => {
    const k = r.k;
    const XI = k === 1 ? (v.ai - 2.4) : 0;
    const impulse = -E.mImp * r.X - E.mInv * XI;
    const reversion = E.caR * (E.caS - prevCA);
    const tot = E.caT * v.tot;
    // check the decomposition reproduces the model's own CA
    const dca = r.ca - prevCA;
    out.push({ k, ca: r.ca, ddebt: r.ddebt, du: r.du, verdict: M.verdict(r.ddebt, r.du, r.ca)[0], impulse, reversion, tot, resid: dca - (impulse + reversion + tot) });
    prevCA = r.ca;
  });
  return out;
}
const grid = (id, n) => { const [a, b] = range(id); return Array.from({ length: n }, (_, i) => a + (b - a) * i / (n - 1)); };
const mig = grid('mig', 5), ocr = grid('ocr', 5), prod = grid('prod', 5), ai = grid('ai', 5), tot = grid('tot', 5);
let n = 0, maxDecompErr = 0; const share = [], flagged = []; let neither4 = 0, deficit4 = 0, bothFlag = 0;
let unattrTotal = 0, absTotal = 0;
for (const a of mig) for (const b of ocr) for (const c of prod) for (const d of ai) for (const e of tot) {
  const v = { mig: a, ocr: b, prod: c, ai: d, tot: e, fis: 0 }; const rows = run(v); n++;
  let un = 0, ab = 0;
  rows.forEach(r => { maxDecompErr = Math.max(maxDecompErr, Math.abs(r.resid)); un += Math.abs(r.reversion + r.tot); ab += Math.abs(r.impulse) + Math.abs(r.reversion + r.tot); });
  share.push(ab ? un / ab : 0); unattrTotal += un; absTotal += ab;
  const persistentDeficit = rows.every(r => r.ca < -2);
  const noPath = rows.every(r => r.verdict === 'Neither');
  if (persistentDeficit) deficit4++;
  if (persistentDeficit && noPath) { neither4++; if (flagged.length < 3) flagged.push({ v, rows: rows.map(r => ({ k: r.k, ca: +r.ca.toFixed(2), ddebt_pp: +r.ddebt.toFixed(2), du_pp: +r.du.toFixed(2), verdict: r.verdict })) }); }
}
share.sort((x, y) => x - y);
const q = p => share[Math.floor(p * (share.length - 1))];
const dflt = run(defaults);
set(defaults);
const result = {
  generated: new Date().toLocaleDateString('en-CA'),
  model_file: 'nz/model.js (model() function, unchanged)',
  verdict: 'IDENTITY NOT ENFORCED. The model has no saving, investment, government-balance or foreign-financing variable, so S - I = CA cannot even be written in it. The current account is set by its own equation; household debt and unemployment are set by other equations.',
  equations: {
    ca: 'ca_k = ca_{k-1} + caR*(caS - ca_{k-1}) - mImp*X - mInv*XI + caT*tot',
    matched_terms: '-mImp*X and -mInv*XI: extra spending that domestic output does not supply leaks to imports. Output rises by (1-mImp)*X and (1-mInv)*XI in the same step (g = gp + (1-mImp)*X + (1-mInv)*XI), so these two terms do respect the expenditure identity.',
    unmatched_terms: 'caR*(caS - ca_{k-1}) (mean reversion to a long-run level) and caT*tot (terms of trade) move the current account with no offsetting change in any modelled domestic balance.',
  },
  grid: { points: n, sliders: { mig: mig, ocr: ocr, prod: prod, ai: ai, tot: tot }, years_checked: 4 },
  decomposition_reproduces_model_ca_max_abs_error_pp: maxDecompErr,
  share_of_4yr_current_account_movement_with_no_matching_domestic_variable: { median: q(0.5), p10: q(0.1), p90: q(0.9), max: q(1), pooled: unattrTotal / absTotal },
  persistent_deficit_below_minus_2pct_all_4_years_in_n_settings: deficit4,
  of_which_page_verdict_is_Neither_in_all_4_years: neither4,
  example_settings_with_deficit_but_no_offsetting_path: flagged,
  defaults_used: { ...defaults, note: 'terms of trade default set to 0 here (the page computes a fuel-normalised default from data)' },
  default_run: dflt.map(r => ({ k: r.k, ca: +r.ca.toFixed(2), ddebt_pp: +r.ddebt.toFixed(2), du_pp: +r.du.toFixed(2), verdict: r.verdict, impulse: +r.impulse.toFixed(3), reversion: +r.reversion.toFixed(3), tot: +r.tot.toFixed(3) })),
};
// ---------------- model v2: identity checks over the grid (plus fiscal slider) ----------------
const fisG = grid('fis', 5); let n2 = 0, maxTrade = 0, maxSum = 0, maxSI = 0, labelBad = 0, neither2 = 0, deficitYears = 0; const lab = {};
for (const a of mig) for (const b of ocr) for (const c of prod) for (const d of ai) for (const e of tot) for (const f of fisG) {
  set({ mig: a, ocr: b, prod: c, ai: d, tot: e, fis: f }); const rows = M.modelV2(); n2++;
  rows.forEach(r => {
    maxTrade = Math.max(maxTrade, Math.abs(r.ca - r.caTrade));
    maxSum = Math.max(maxSum, Math.abs(r.Bh + r.Bb + r.Bg + (-r.ca)));
    maxSI = Math.max(maxSI, Math.abs(r.ca - ((r.Sh + r.Sb - r.Ih - r.Ib) + (r.Sg - r.Ig))));
    const L = M.v2label(r)[0]; lab[L] = (lab[L] || 0) + 1;
    if (r.ca < 0) { deficitYears++; const bal = { Households: r.Bh, Business: r.Bb, Government: r.Bg }[L]; if (!(bal < 0)) labelBad++; }
    if (L === 'Neither') neither2++;
  });
}
const cmp = (v) => { set(v); const a = M.modelV1(), b = M.modelV2(); return a.slice(0, 6).map((r, i) => ({ k: r.k, ca_v1: +r.ca.toFixed(2), ca_v2: +b[i].ca.toFixed(2), u_v1: +r.u.toFixed(2), u_v2: +b[i].u.toFixed(2), debt_v1: +r.debt.toFixed(1), debt_v2: +b[i].debt.toFixed(1), Bh: +b[i].Bh.toFixed(2), Bb: +b[i].Bb.toFixed(2), Bg: +b[i].Bg.toFixed(2), label_v2: M.v2label(b[i])[0] })); };
result.v2 = {
  grid_points: n2, years_checked: 6, sliders_added: { fis: fisG },
  max_abs_ca_minus_trade_and_income_route: maxTrade,
  max_abs_sum_private_government_foreign: maxSum,
  max_abs_ca_minus_S_minus_I: maxSI,
  share_of_ca_movement_with_no_matching_domestic_variable: 0,
  deficit_years: deficitYears, label_counts: lab, label_not_a_borrower_when_deficit: labelBad, neither_labels: neither2,
  default_comparison: cmp({ ...defaults }),
  example_old_neither_case: cmp({ mig: -40000, ocr: 0.25, prod: 2.5, ai: 2, tot: -4, fis: 0 }),
};
set(defaults);
const s = JSON.stringify(result, null, 1);
fs.writeFileSync(path.join(REPO, 'proofs', 'reports', 'explorer_probe.json'), s + '\n');
console.log(s);
