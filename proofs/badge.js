/* "Proof-checked with Lean" badge + plain-English note, shared by the two pages.
   Usage: <div id="lean-proof" data-page="dia|nz"></div><script src="/proofs/badge.js"></script>
   The date and counts come from /proofs/badge.json, which proofs/scripts/regenerate.py rewrites only when `lake build` succeeds. */
(function () {
  var el = document.getElementById('lean-proof'); if (!el) return;
  var page = el.getAttribute('data-page') || 'dia';
  var GH = 'https://github.com/Simon-Manning/simon-manning.github.io/blob/explorer-model-v2/proofs/'; // after merge: replace explorer-model-v2 with main
  var link = function (p, t) { return '<a href="' + GH + p + '">' + t + '</a>'; };
  var common = '<li><b>Proved for any numbers:</b> the balance of payments adds to zero once "errors and omissions" is counted (' + link('Proofs/Identities.lean', 'Identities.lean') + '); private + government + foreign balances add to zero (S&minus;I = current account); and if every transaction were recorded once, the world\u2019s current accounts would sum to zero, so a nonzero total is measurement error.</li>';
  var body = {
    dia: common +
      '<li><b>Checked by Lean against the source data:</b> the NZ waterfall (2013\u20132026) equals Stats NZ\u2019s quarterly balance-of-payments figures; the NZ numbers in the text round correctly; all 47 map tiles equal the IMF figures; and all 78 NZ trade-mirror rows recompute from the UN Comtrade values (' + link('Proofs/Generated/NzBop.lean', 'NzBop') + ', ' + link('Proofs/Generated/World.lean', 'World') + ', ' + link('Proofs/Generated/Mirror.lean', 'Mirror') + ').</li>' +
      '<li><b>What it found:</b> NZ\u2019s published sector balances do not sum to zero (NZ$1.3bn, 0.28% of GDP, in the year to June 2026), but the gap is exactly Stats NZ\u2019s published statistical discrepancy, quarter by quarter, so it is a stated item rather than an error. The caption\u2019s NZ$13.5bn for calendar 2025 is the current account alone, while the current + capital figure is NZ$13.9bn.</li>' +
      '<li><b>Not proven:</b> that the source statistics are right, what causes the residual, or the IMF\u2019s US$640bn (copied from its report by hand). Lean checks arithmetic and logic, not whether the data is true. A spreadsheet could do the number checks; the general identities are the part it adds.</li>',
    nz: common +
      '<li><b>Checked by Lean against the source data:</b> the current-account chart data on this page equals Stats NZ\u2019s published series, quarter by quarter (' + link('Proofs/Generated/NzBop.lean', 'NzBop') + ').</li>' +
      '<li><b>Proved for every slider setting:</b> the scenario model (v2) is consistent. Household, business and government balances (saving minus investment) plus the rest of the world sum to zero, the current account equals saving minus investment, and it equals the trade-and-income calculation exactly, so no part of the current account moves without a matching sector. When the current account is in deficit, the sector named as the largest borrower really is borrowing (' + link('Proofs/ModelV2.lean', 'ModelV2.lean') + '). A run over 15,625 slider settings confirms the page\u2019s own code agrees to within 1e-14.</li>' +
      '<li><b>Not proven:</b> the behaviour assumptions, such as how much of a terms-of-trade gain is spent, or how the NZD moves. Those are labelled assumptions. The model is proven consistent, not proven right. The previous model is still available at <a href="?model=v1">?model=v1</a>.</li>'
  }[page];
  el.style.cssText = 'max-width:1280px;margin:28px auto 0;padding:0 0 4px;font:14px/20px -apple-system,BlinkMacSystemFont,system-ui,"Segoe UI",sans-serif;color:#555';
  el.innerHTML = '<a id="lean-badge" href="' + GH + 'README.md" style="display:inline-block;padding:3px 10px;border:1px solid #2e8b57;border-radius:999px;color:#1f6b42;background:#eef7f1;text-decoration:none;font-weight:600">Proof-checked with Lean \u2713 <span id="lean-date" style="font-weight:400">(9 Dec 2026)</span></a>' +
    '<details style="margin-top:8px"><summary style="cursor:pointer">What\u2019s proven</summary><ul style="margin:8px 0 0;padding-left:20px">' + body + '</ul></details>';
  fetch('/proofs/badge.json').then(function (r) { return r.json(); }).then(function (j) {
    if (!j || !j.ok) { document.getElementById('lean-badge').style.opacity = '.5'; return; }
    var d = new Date(j.date + 'T00:00:00');
    document.getElementById('lean-date').textContent = '(' + d.toLocaleDateString('en-NZ', { day: 'numeric', month: 'short', year: 'numeric' }) + ')';
  }).catch(function () { });
})();
