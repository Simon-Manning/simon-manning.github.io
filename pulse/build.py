#!/usr/bin/env python3
"""Build pulse/index.html from saved X search results and official NZ series."""
import json, html, datetime, zoneinfo, pathlib

D = pathlib.Path(__file__).parent
NZ = D.parent / "nz" / "data"

def load(f):
    return {p["id"]: p for p in json.loads((D / "data" / f).read_text())}

def load_nz(name):
    return json.loads((NZ / name).read_text())

POSTS = {**load("ai.json"), **load("macro.json"), **load("pettis.json")}

AI_SUM = (
    'A launch week for OpenAI and a funding scare for the AI build-out. OpenAI’s release of GPT-6.3 Astra was the '
    'most-liked AI post, at about 90,600 likes; Sam Altman asked users to “forgive us for the last model” and said '
    'subscription limits would triple compared with GPT-6.2. Elon Musk predicted agents will use 1,000 times more '
    'tokens than humans within two to three years. Google shipped Gemini Transcribe speech models, AlphaFold Kinome '
    'for cell signalling and Gemini glasses that went on sale, and Anthropic published evidence that pretraining '
    'data can contribute to model misalignment. The money side was shakier. Nscale paused a West Virginia data '
    'centre for Anthropic amid a cash crunch, Musk warned there is “little hope” for non-investment-grade AI '
    'companies without other income to raise debt, and The Kobeissi Letter reported hedge funds’ AI exposure down '
    'to about 20% of their global book, the lowest since August 2025. A wave of AI-assisted hacking, which even took '
    'the RBNZ website offline, rounded out the week.'
)
MAC_SUM = (
    'A hawkish Fed, a surging dollar and a weaker week for risk. The Fed under Chair Kevin Warsh raised rates by 25bp '
    'to 4.00–4.25% on 9 December (US time) and its dot plot shows two more hikes in 2027; by 13 December the odds of a '
    'January hike were above 80% (Barchart), even though November CPI edged down (Reuters). The most-liked macro post, '
    'at about 6,000 likes, was Representative Tim Burchett calling for the Fed to be abolished; Bill Ackman warned the '
    'hike could tip the US into recession, and Governor Waller said he “read it, and deleted it” of an email from Trump '
    'about rate cuts. The US dollar index hit its strongest level since March 2025, the S&P 500 fell 3.2% on the week '
    '(Global Markets Observer), and the US 10-year yield ended at 4.89% (interest.co.nz, 12 Dec). Oil fell about 25% '
    'from end-October on hopes of Middle East de-escalation. US data were mixed: household net worth fell $1.3 trillion '
    'in Q3, margin debt had its biggest monthly fall on record, and semiconductor imports hit a record $16.5 billion '
    'in October. The full October trade release confirms capital goods at a record 47.0% of goods imports (box below).'
)
PETTIS_SUM = (
    'Pettis spent the week on global imbalances and who absorbs China’s surplus. He noted WSJ figures that China now '
    'makes about 30% of the world’s manufactured goods, against 5% in 2000, and that Goldman Sachs has dropped its rule '
    'of thumb that Chinese growth lifts output elsewhere, because Chinese exports now crowd out other producers. He '
    'quoted Brad Setser on why Europe’s auto sector anchors its industry, as Caixin reported Chinese car exports passing '
    '10 million in a year for the first time (10.3 million in 11 months, up 62.4%). On China’s December Economic Work '
    'Conference, he said Beijing promised “more balanced trade” but in practice plans to lift consumption by '
    'supporting the supply side, which in his framework widens the gap between production and household demand. He '
    'welcomed Paul Krugman’s shift to accepting that persistent imbalances behave differently from what balanced-trade '
    'models predict, agreed with Greg Ip that if the West intervenes it must choose the least distortionary tools, and '
    'flagged 4.5 trillion yuan of overdue local-government payments. Most relevant to this page, he replied to Branko '
    'Milanović that excess production and saving help the world only if they finance additional productive investment '
    'in capital-constrained economies. Applying the checklist to the US (this page’s reading, not his): the Fed hike '
    'and a strong dollar subsidise US imports and tax US producers, and the US keeps absorbing foreign saving. But 47% '
    'of that absorption is now capital goods, largely AI hardware, so foreign saving is funding investment as Pettis '
    'says it should. Simon’s point holds as a gradient: the US is behaving a little like a developing economy absorbing '
    'high-tech capital. The test is investment quality. Nscale’s pause, the fall in household net worth and a large '
    'fiscal deficit show the risk that part of the inflow still ends up funding consumption or losses. New Zealand is '
    'on the receiving end of the strong dollar: a weaker kiwi is a transfer from importing households to exporters.'
)
PETTIS_PUSHBACK = (
    'Pettis argues the West will have to intervene against China’s surplus and should pick the least distortionary '
    'tools. A market-oriented reader can accept the diagnosis, that soft budget constraints and state credit let '
    'Chinese firms keep producing at a loss, and still prefer a different cure. The distortion is state-made, so the '
    'first fix is pressure on the subsidies themselves and on Beijing to let household incomes, interest rates and '
    'the renminbi rise, rather than tariffs that tax Western consumers and invite retaliation. At home, Europe can close '
    'much of its cost gap by cutting its own energy, tax and permitting burdens. This week also showed market discipline '
    'working in the US: an over-leveraged AI developer paused construction when funding dried up, which is exactly the '
    'hard budget constraint Pettis says China lacks. If the AI investment pays off, the gains reach workers through '
    'productivity and wages without new redistribution.'
)
AI = [
    ('2131466959531442389', 'OpenAI released GPT-6.3 Astra, saying it “sets the frontier across coding, visual design, and professional work”, with 3x more usage for Plus, Pro and Business. The most-liked AI post of the week.'),
    ('2131470192236515461', 'Sam Altman: “Please forgive us for the last model. We are so back.” The model made its own launch video.'),
    ('2131482624455745896', 'Elon Musk: agents will use 1,000 times more tokens than humans within two to three years.'),
    ('2131129311134650805', 'OpenAI: GPT-6.2 Astra wrote its own software to turn raw cryo-electron microscopy images into a 3D protein map in hours, work that usually takes weeks.'),
    ('2131077945620086944', 'Sundar Pichai introduced Gemini Transcribe 1 and Transcribe Live 1, speech-to-text models for real-time voice agents; Live 1 ranks first on Voice Arena for streaming.'),
    ('2131026645905551768', 'Google DeepMind launched AlphaFold Kinome, which predicts how cells process signals, “one step closer to creating a virtual cell.”'),
    ('2131009276743188762', 'The Kobeissi Letter: Musk warned there is “little hope” for non-investment-grade AI companies without other major income to raise debt, after Nscale paused a major data centre for Anthropic in West Virginia.'),
    ('2130790798488994004', 'Anthropic presented evidence that pretraining data can contribute to model misalignment and recommended filtering high-risk data out of pretraining.'),
]
MAC = [
    ('2131802229330018755', 'Unusual Whales: Representative Tim Burchett called for the Federal Reserve to be abolished after the rate hike. The most-liked macro post.'),
    ('2131483196550181097', 'The Kobeissi Letter: US nominal GDP has risen $13.1 trillion since 2020 to a record $33.1 trillion, up 65% in six years, amid the AI boom.'),
    ('2131146437870412007', 'Polymarket: Bill Ackman warned markets are signalling the Fed’s rate hike will push the US into recession.'),
    ('2130771430337925552', 'Peter Schiff: gold rose more than $90 and silver more than $2 after the “too-little, too-late” 25bp hike, on bets the Fed will soon be forced to pivot.'),
    ('2131009984230007279', 'Citi expects one more 25bp Fed hike in January, then 75bp of cuts later in 2027, leaving rates 50bp below current levels.'),
    ('2131455876569420038', 'The Kobeissi Letter: US semiconductor imports rose $2.2 billion in October to a record $16.5 billion, up 187% on a year earlier.'),
    ('2131429049503187141', 'The Kobeissi Letter: US margin debt fell $88 billion in November to $1.36 trillion, the biggest monthly drop on record.'),
    ('2131528254863327588', 'The Kobeissi Letter: US household net worth fell $1.3 trillion in Q3 2026 to $186.0 trillion, the largest quarterly decline since Q3 2022.'),
]
PETTIS = [
    ('2131616510531748254', 'Paul Krugman has “shifted decisively” towards recognising that large, persistent trade imbalances affect the global economy very differently from what balanced-trade models predict.'),
    ('2129881018194891147', 'WSJ via Pettis: China makes about 30% of global manufacturing, up from 5% in 2000, a share rarely seen in economic history.'),
    ('2129888796481384688', 'Goldman Sachs has dropped its rule of thumb that 1% faster Chinese growth lifts output elsewhere by 0.2%, because Chinese exports now crowd out other producers.'),
    ('2131230443748180331', 'Brad Setser and Michael Weilandt: the auto sector anchors Europe’s industry, generating demand for European steel and semiconductors.'),
    ('2131257522296414643', 'As China expanded PhD places to absorb unemployed graduates, the unemployment problem shifted to PhD graduates.'),
    ('2131261678839029835', 'On China’s Work Conference: Beijing promised “more balanced trade” but plans to raise consumption by supporting the supply side.'),
    ('2130163769154343382', 'Agreeing with Greg Ip: if Western governments intervene, they must choose the most efficient and least distortionary ways of doing so.'),
    ('2131953467438821504', 'Reply to Branko Milanović: surplus production helps the world only if the excess saving finances additional productive investment in capital-constrained economies.'),
    ('2132122211645591824', 'Bloomberg via Pettis: local governments and their affiliates owe 4.5 trillion yuan of overdue payments, more than 3% of China’s GDP.'),
]

def fmt(n):
    return f"{n/1e6:.1f}M" if n >= 1e6 else f"{n/1e3:.1f}K" if n >= 1e3 else str(n)

def card(pid, take):
    p = POSTS[pid]
    d = datetime.datetime.fromisoformat(p["created_at"].replace("Z", "+00:00")).astimezone(
        zoneinfo.ZoneInfo("Pacific/Auckland")
    )
    return (
        f'<article><div class="meta"><a href="https://x.com/{p["user"]}">@{p["user"]}</a> · {d:%-d %b}</div>'
        f"<p>{html.escape(take)}</p><div class=\"eng\">♥ {fmt(p['likes'])} · "
        f'<a href="{p["url"]}">View post →</a></div></article>'
    )

def section(title, summ, items):
    return (
        f"<h2>{title}</h2><div class=\"nut\"><strong>Week in a nutshell.</strong> {html.escape(summ)}</div>"
        + "".join(card(*i) for i in items)
    )

def spark(values, w=88, h=22):
    vals = [v for v in values if v is not None]
    if len(vals) < 2:
        return ""
    mn, mx = min(vals), max(vals)
    rng = mx - mn or 1
    pts = []
    for i, v in enumerate(vals):
        x = i / (len(vals) - 1) * (w - 2) + 1
        y = h - ((v - mn) / rng) * (h - 4) - 2
        pts.append(f"{x:.1f},{y:.1f}")
    return (
        f'<svg class="spark" width="{w}" height="{h}" viewBox="0 0 {w} {h}" aria-hidden="true">'
        f'<polyline fill="none" stroke="#444" stroke-width="1.4" points="{" ".join(pts)}"/></svg>'
    )

def series_tail(data, key, n=24):
    return [v for _, v in data["series"][key][-n:]]

mig = load_nz("migration.json")
une = load_nz("unemployment.json")
wag = load_nz("wages.json")
vis = load_nz("work_visas.json")

def fmt_num(n, kind="int"):
    if kind == "people":
        sign = "+" if n > 0 else ""
        return f"{sign}{n:,.0f}"
    if kind == "pct":
        return f"{n:.1f}%"
    if kind == "pp":
        sign = "+" if n > 0 else ""
        return f"{sign}{n:.2f}pp"
    if isinstance(n, float) and not n.is_integer():
        return f"{n:,.2f}"
    return f"{n:,.0f}"

rows = [
    {
        "label": "Net migration, annual",
        "value": f"{mig['series']['Net migration (12 months)'][-1][1]:+,.0f}",
        "asof": "Year to October 2026 (provisional)",
        "note": "New this week. The September year was revised to +20,767 from the provisional +22,600 published in November. Monthly net gain: +3,747 in October, after +3,913 in September (provisional).",
        "source": "Stats NZ, International migration: October 2026",
        "url": "https://www.stats.govt.nz/information-releases/international-migration-october-2026/",
        "date": "10 Dec 2026",
        "spark": spark(series_tail(mig, "Net migration (12 months)", 36)),
    },
    {
        "label": "Unemployment rate",
        "value": "5.7%",
        "asof": "September 2026 quarter",
        "note": "Highest since September 2015, up from 5.6% in the June quarter. No new release this week; December-quarter figures are due in early February.",
        "source": "Stats NZ, Household Labour Force Survey",
        "url": "https://www.stats.govt.nz/information-releases/labour-market-statistics-september-2026-quarter/",
        "date": "4 Nov 2026",
        "spark": spark(series_tail(une, "Unemployment rate", 24)),
    },
    {
        "label": "Number unemployed",
        "value": "174,000",
        "asof": "September 2026 quarter",
        "note": "Up about 3,000 from 171,000 in the June quarter. Employment was 2,891,000, down from 2,896,000, even as the working-age population rose by about 13,000.",
        "source": "Stats NZ, Household Labour Force Survey",
        "url": "https://www.stats.govt.nz/information-releases/labour-market-statistics-september-2026-quarter/",
        "date": "4 Nov 2026",
        "spark": "",
    },
    {
        "label": "Wage growth vs CPI",
        "value": "LCI +2.1%; QES +2.89%; real −0.82pp",
        "asof": "September 2026 quarter",
        "note": "Labour Cost Index all salary and wage rates +2.1% year on year; QES average ordinary-time hourly earnings +2.89% to $44.86. CPI all groups was +3.71% (released 22 Oct 2026), so real average hourly earnings fell for a second quarter.",
        "source": "Stats NZ, labour market statistics and CPI",
        "url": "https://www.stats.govt.nz/information-releases/labour-market-statistics-september-2026-quarter/",
        "date": "4 Nov 2026 (CPI 22 Oct 2026)",
        "spark": spark(series_tail(wag, "Real wage growth (QES - CPI)", 24)),
    },
    {
        "label": "Work-visa approvals",
        "value": "19,845",
        "asof": "October 2026",
        "note": "Slightly down from 20,109 in October 2025; September was 20,199. 202,719 work visas were approved in the 12 months to October, up 5.9% on a year earlier; 209,280 people held work visas at the end of October, a record for the month. November figures were not out by 14 December. The trend line shows the official monthly series to September.",
        "source": "Immigration NZ data, reported by interest.co.nz",
        "url": "https://www.interest.co.nz/economy/141112/almost-4700-residence-visas-and-20000-work-visas-approved-october-while-overseas",
        "date": "Nov 2026 (official INZ table to Sep 2026)",
        "spark": spark(series_tail(vis, "Approved, month (current FY)", 12)),
    },
]

US_TAKE = (
    'The full October release confirms the shift and nudges it further: capital goods were 47.0% of goods imports '
    '(advance estimate 46.9%), up from 37.1% a year earlier and about 27% in early 2025, while consumer goods fell to '
    '16.8% from 20.5%. Capital-goods imports were 81% higher than a year earlier, with semiconductor imports alone at a record $16.5 billion (The Kobeissi Letter), so the '
    'deficit is increasingly investment-driven, a gradient towards a US that absorbs high tech the way a developing '
    'economy absorbs foreign investment. Counter-risks: whether the AI investment pays off (this week’s Nscale pause '
    'and hedge funds cutting AI exposure), and whether falling household net worth and a large fiscal deficit mean '
    'foreign capital is still indirectly funding consumption. No newer month is out; November is due in January.'
)

us = json.loads((D / "data" / "us_enduse.json").read_text())
_u = us["series"]; _l = _u[-1]; _y = next(x for x in _u if x["month"] == f"{int(_l['month'][:4]) - 1}{_l['month'][4:]}")
_mn = lambda m: datetime.date(int(m[:4]), int(m[5:]), 1).strftime("%B %Y")
us_html = f"""
<div class="push"><strong>US deficit: capital vs consumer goods ({_mn(_l['month'])}, full release).</strong>
<table class="tracker"><thead><tr><th></th><th>{_mn(_l['month'])}</th><th>{_mn(_y['month'])}</th></tr></thead><tbody>
<tr><td>Capital goods imports</td><td class="num">${_l['capital_bn']:.1f}bn · {_l['capital_share']:.1f}%</td><td class="num">${_y['capital_bn']:.1f}bn · {_y['capital_share']:.1f}%</td></tr>
<tr><td>Consumer goods imports</td><td class="num">${_l['consumer_bn']:.1f}bn · {_l['consumer_share']:.1f}%</td><td class="num">${_y['consumer_bn']:.1f}bn · {_y['consumer_share']:.1f}%</td></tr>
<tr><td>Total goods imports</td><td class="num">${_l['imports_bn']:.1f}bn</td><td class="num">${_y['imports_bn']:.1f}bn</td></tr>
<tr><td>Goods deficit</td><td class="num">${_l['goods_deficit_bn']:.1f}bn</td><td class="num">${_y['goods_deficit_bn']:.1f}bn</td></tr>
<tr><td>Capital-goods share of imports, {_mn(_u[0]['month'])}–{_mn(_l['month'])}</td><td class="sparkcell" colspan="2">{spark([x['capital_share'] for x in _u])}</td></tr>
</tbody></table>
<p>{html.escape(US_TAKE)}</p>
<div class="asof">Census basis, seasonally adjusted; capital goods exclude autos (a separate end-use category). Sources: <a href="{us['source_latest_url']}">{html.escape(us['source_latest'])}</a>; history from <a href="{us['source_history_url']}">{html.escape(us['source_history'])}</a>. Next: {html.escape(us['next_release'])}.</div>
</div>
"""

nz_html = """
<h2>New Zealand</h2>
<div class="nut"><strong>Week in a nutshell.</strong> The Reserve Bank raised the OCR by 25bp to 3.00% on 9 December and said further increases are likely. The main banks lifted floating mortgage rates by 0.25 points, but around 90% of home lending is fixed and fixed rates didn’t move. The kiwi still fell to a fresh 17-year low just under US$0.536 on 11 December, as the US dollar surged, and ended the week at 53.8 US cents. There were no new trade, terms-of-trade or productivity figures this week.</div>
<div class="prose">
<p>Trade: no new figures this week. Stats NZ’s September-quarter figures put exports of goods and services at $27.7 billion, up 8.8% on a year earlier, and imports at $34.9 billion, up 14%, a quarterly deficit of about $7.2 billion (our arithmetic) (<a href="https://www.stats.govt.nz/information-releases/international-trade-september-2026-quarter/">Stats NZ, International trade: September 2026 quarter</a>, 2 Dec 2026). The annual goods deficit to October was $7.5 billion, up from $2.3 billion a year earlier (<a href="https://www.stats.govt.nz/information-releases/overseas-merchandise-trade-october-2026/">Stats NZ, Overseas merchandise trade: October 2026</a>, 19 Nov 2026). The current-account deficit is still 3.2% of GDP in the year to June (<a href="https://www.stats.govt.nz/information-releases/balance-of-payments-and-international-investment-position-june-2026-quarter/">Stats NZ, Balance of payments: June 2026 quarter</a>, 16 Sep 2026); September-quarter balance of payments, November goods trade and September-quarter GDP are all due later in December.</p>
<p>The New Zealand dollar hit a new 17-year low just under 53.6 US cents on 11 December, with the TWI-5 just over 58.2 (<a href="https://www.interest.co.nz/economy/141498/review-things-you-need-know-you-sign-friday-global-mood-turns-dark-rbnz-warns-others">interest.co.nz</a>, 11 Dec 2026), and ended the week at 53.8 US cents and a TWI-5 of 58.4 (<a href="https://www.interest.co.nz/economy/141502/ai-based-criminal-hacking-spreads-us-services-inflation-borderline-disturbing-china">interest.co.nz weekend briefing</a>, 12 Dec 2026). The RBNZ’s own daily rate was US$0.5421 on 9 December, and the November average US$0.5538, down from US$0.5632 in October (<a href="https://www.rbnz.govt.nz/statistics/series/exchange-and-interest-rates/exchange-rates-and-the-trade-weighted-index">RBNZ B1</a>). An OCR hike usually supports a currency; this week the US dollar index’s climb to its strongest since March 2025 swamped it. For households, the weak kiwi raises the cost of the roughly 24% of consumption that is imported goods. Import prices for goods were 15.6% higher in the September quarter than a year earlier (<a href="https://www.rbnz.govt.nz/statistics/series/economic-indicators/overseas-trade">RBNZ M8, from Stats NZ</a>, 2 Dec 2026). The offset this week was oil: Brent was about US$89 a barrel on 11 December, and prices have fallen about 25% since the end of October (<a href="https://www.interest.co.nz/economy/141502/ai-based-criminal-hacking-spreads-us-services-inflation-borderline-disturbing-china">interest.co.nz</a>, 12 Dec 2026), which should start to ease petrol and diesel prices. November’s selected price indexes are due mid-December.</p>
<p>Terms of trade: no new official figures. Goods export prices were up 7.6% on the year in the September quarter against 15.6% for import prices, leaving the goods terms of trade 6.9% lower than a year earlier (<a href="https://www.stats.govt.nz/information-releases/international-trade-september-2026-quarter/">Stats NZ</a>, 2 Dec 2026). The last dairy auction, on 1 December, fell 3.6% (<a href="https://www.globaldairytrade.info/blog/behind-the-market-gdt-trading-event-417">GDT, Trading Event 417</a>, 2 Dec 2026); the next is on 15 December. ANZ’s world commodity price index rose 2.0% in November and 3.8% in NZ-dollar terms (<a href="https://www.interest.co.nz/economy/141338/review-things-you-need-know-you-sign-friday-td-rate-offers-stir-card-activity-rise">interest.co.nz</a>, 4 Dec 2026). Meat processors reported price resistance for sheepmeat in China, partly offset by the weaker kiwi (<a href="https://www.interest.co.nz/economy/141498/review-things-you-need-know-you-sign-friday-global-mood-turns-dark-rbnz-warns-others">interest.co.nz</a>, 11 Dec 2026). In Pettis’s terms, the weak currency is a quiet transfer from importing households to exporters.</p>
<p>No new productivity figures. Real GDP per person was $13,410 in the June 2026 quarter (2009/10 prices), up 0.08% on the quarter and still below the September 2022 peak of $13,718 (<a href="https://www.stats.govt.nz/information-releases/gross-domestic-product-june-2026-quarter/">Stats NZ, GDP: June 2026 quarter</a>, 17 Sep 2026). September-quarter GDP is due in December.</p>
<p>Mortgages: the RBNZ raised the OCR to 3.00% from 2.75% on 9 December and said “further increases in the OCR are likely to be required” (<a href="https://www.rbnz.govt.nz/monetary-policy/monetary-policy-statement/monetary-policy-statements/2026/dec-12-09/monetary-policy-statement-december-2026">RBNZ Monetary Policy Statement</a>, 9 Dec 2026). Its forecast track reportedly peaks at 3.5% (<a href="https://www.asianinsider.co.nz/ocr-3-percent-floating-rates-rise-december-2026/">Asian Insider, citing BusinessDesk and NZ Adviser</a>, 10 Dec 2026); the next decision is on 10 February 2027. The main banks passed the 0.25-point rise on to floating rates: ANZ to 6.54%, BNZ 6.59%, Kiwibank 6.50% and Westpac 6.64%, mostly effective for existing borrowers between 17 and 29 December (<a href="https://www.interest.co.nz/personal-finance/140832/ocr-hike-brings-quick-response-one-main-bank-which-raises-its-floating">interest.co.nz</a>, 9 Dec 2026). Fixed rates didn’t change, and ANZ said about 92% of its home lending is fixed (<a href="https://www.anz.com.au/newsroom/new-zealand/2026/12/anz-makes-changes-to-savings-and-floating-home-loan-rates/">ANZ NZ</a>, 9 Dec 2026). On a $500,000 floating loan, 0.25 points adds about $1,250 a year in interest (our arithmetic). Borrowers refixing face carded one-year rates of 5.48% at end-November, down from 5.54%, with floating at 6.43% before the hike (<a href="https://www.rbnz.govt.nz/statistics/series/exchange-and-interest-rates/new-residential-mortgage-standard-interest-rates">RBNZ B20</a>, 7 Dec 2026). With the RBNZ signalling more hikes, fixed rates are the ones to watch. Housing lending was $406.2 billion in October, up 5.2% on a year earlier (<a href="https://www.rbnz.govt.nz/statistics/series/lending-and-monetary/registered-banks-and-non-bank-lending-institutions-sector-lending">RBNZ C5</a>, 30 Nov 2026). House prices were down 2.1% on the year in October (<a href="https://www.reinz.co.nz/Web/Web/News/News-Articles/Market-updates/Regional_price_strength_stands_out_as_October_sales_pace_slows.aspx">REINZ</a>, 13 Nov 2026); November figures are due mid-December. The RBNZ also advised households to hold an account with a second bank as a precaution against AI-driven cyber threats, and its website was then taken offline (<a href="https://www.interest.co.nz/economy/141498/review-things-you-need-know-you-sign-friday-global-mood-turns-dark-rbnz-warns-others">interest.co.nz</a>, 11 Dec 2026).</p>
</div>
"""

tracker_rows = []
for r in rows:
    tracker_rows.append(
        "<tr>"
        f"<td><strong>{html.escape(r['label'])}</strong><div class=\"note\">{html.escape(r['note'])}</div></td>"
        f"<td class=\"num\">{html.escape(r['value'])}<div class=\"asof\">{html.escape(r['asof'])}</div></td>"
        f"<td class=\"sparkcell\">{r['spark']}</td>"
        f"<td class=\"src\"><a href=\"{r['url']}\">{html.escape(r['source'])}</a><div class=\"asof\">{html.escape(r['date'])}</div></td>"
        "</tr>"
    )

thesis = (
    'The new data this week is October migration. Net migration of +22,501 in the year to October is up from a revised '
    '+20,767 in the year to September, with a further +3,747 in the month (Stats NZ, provisional). So inflows are '
    'picking up again from low levels while unemployment sits at 5.7% (174,000 people) and real hourly earnings are '
    'falling (QES +2.89% against CPI of 3.71%). Immigration NZ still approved 202,719 work visas in the year to October, '
    'up 5.9%. That supports the labour half of the thesis, but there is no new labour or wage data to test it. On the '
    'housing half, migration is far below earlier peaks, house prices are still down on the year and the OCR has just '
    'risen, so the housing and mortgage-debt channel isn’t reigniting yet; housing credit is growing 5.2% a year. The '
    'currency link still isn’t visible: the kiwi’s fall to a 17-year low came in a week of US dollar strength and an '
    'RBNZ hike, not a migration shift. Overall, this week doesn’t change the thesis.'
)

tracker_html = f"""
<h2>NZ labour &amp; migration tracker</h2>
<div class="nut"><strong>Thesis check: doesn’t change it (migration edged up in October, but there is no new labour data, housing is soft, and the kiwi’s slide is driven by the US dollar).</strong> {html.escape(thesis)}</div>
<table class="tracker">
<thead><tr><th>Indicator</th><th>Latest</th><th>Trend</th><th>Source</th></tr></thead>
<tbody>
{''.join(tracker_rows)}
</tbody>
</table>
"""

now = datetime.datetime.now(zoneinfo.ZoneInfo("Pacific/Auckland"))
out = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>AI &amp; Macro Pulse · Simon Manning</title><style>
body{{margin:0;font-family:-apple-system,Segoe UI,Helvetica,Arial,sans-serif;color:#222;background:#fafafa;line-height:1.6}}
main{{max-width:720px;margin:0 auto;padding:64px 24px}}
h1{{font-weight:600;font-size:2.2rem;margin:0 0 4px}} .sub{{color:#777;margin:0 0 8px}}
h2{{font-size:.8rem;letter-spacing:.15em;text-transform:uppercase;color:#999;margin:44px 0 12px}}
.nut{{background:#fff;border-left:3px solid #222;padding:12px 16px;margin-bottom:16px;font-size:.95rem}}
article{{background:#fff;border:1px solid #e4e4e4;border-radius:10px;padding:12px 16px;margin:10px 0}}
article p{{margin:4px 0}} .meta,.eng{{font-size:.85rem;color:#888}} a{{color:#222}}
.prose p{{margin:0 0 12px}} .push{{background:#fff;border:1px dashed #bbb;border-radius:10px;padding:12px 16px;margin:12px 0 8px;font-size:.95rem}}
table.tracker{{width:100%;border-collapse:collapse;background:#fff;font-size:.92rem}}
table.tracker th,table.tracker td{{border-bottom:1px solid #eee;padding:10px 8px;vertical-align:top;text-align:left}}
table.tracker th{{font-size:.75rem;letter-spacing:.08em;text-transform:uppercase;color:#888;font-weight:600}}
.note,.asof{{color:#888;font-size:.82rem;margin-top:4px;font-weight:400}}
td.num{{white-space:nowrap}} td.sparkcell{{width:96px}} svg.spark{{display:block}}
footer{{margin-top:56px;color:#aaa;font-size:.85rem}}
</style></head><body><main>
<p><a href="../">← Simon Manning</a></p>
<h1>AI &amp; Macro Pulse</h1>
<p class="sub">The week's most-engaged posts on X about AI and the economy, with a Pettis reading, official New Zealand figures, and a labour-and-migration thesis check.</p>
<p class="sub">Last updated: {now:%-d %B %Y, %-I:%M %p} NZT · covers the past 7 days</p>
{section("Artificial intelligence", AI_SUM, AI)}
{section("Macroeconomics", MAC_SUM, MAC)}
{us_html}
<h2>Pettis lens</h2>
<div class="nut"><strong>Week in a nutshell.</strong> {html.escape(PETTIS_SUM)}</div>
<div class="push"><strong>A market-oriented counterpoint.</strong> {html.escape(PETTIS_PUSHBACK)}</div>
{''.join(card(*i) for i in PETTIS)}
{nz_html}
{tracker_html}
<footer>Data from public X posts via Grok Bot and from the US Census Bureau, Stats NZ, the Reserve Bank of New Zealand, Immigration NZ and ANZ as linked. Engagement figures are a snapshot taken when the page was built. © 2026 Simon Manning</footer>
</main></body></html>"""

(D / "index.html").write_text(out)
print("ok", len(AI) + len(MAC) + len(PETTIS), "posts;", now.isoformat())
