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
    'A busy release week for the frontier labs alongside fresh signs of vendor financing in the AI build-out. '
    'Elon Musk had the most-liked AI post (about 40,500 likes), announcing Grok 4.8 (1.7T) next week and Grok 4.9 '
    '(1.8T, looped) in three to four weeks. Anthropic launched “Claude Conjectures”, releasing hundreds of '
    'AI-generated molecular-biology hypotheses with up to $100 million in grants for scientists to test them. '
    'Google shipped two models: Gemini Titanium for cyber defence and Gemini Helium for high-volume everyday work '
    'at $1.50/$7 per million tokens. OpenAI rolled out GPT-Live-1.2, a multimodal voice model with live video and '
    'screen sharing. On the financing side, the FT reported Nvidia gave Amazon up to 364 days to pay for tens of '
    'billions of dollars of AI chips (and Meta 90 days), allowing 2026 revenue recognition ahead of cash collection.'
)
MAC_SUM = (
    'Global monetary tightening widened and bond yields diverged sharply. The European Central Bank raised rates '
    '25bp to 2.75%—its third hike of 2026—and pushed its return to 2% inflation out to 2029, while the Bank of '
    'Japan raised its overnight call rate to 1.50% in a 7–2 vote on higher inflation. In the US, the 10-year '
    'Treasury yield climbed to 4.98% (interest.co.nz, 19 Dec) and November import prices jumped 0.8% on the month '
    'and 9.7% on the year (BLS), while the New York Fed president warned surging AI investment is adding to '
    'inflation. Bill Ackman drew the most-liked macro post (about 3,300 likes), warning the Fed’s tightening risks '
    'recession and urging it to accept 3% inflation. Canada was the outlier, with November CPI slowing to 2.4%. '
    'Meanwhile China’s 10-year yield fell to a record low of 1.48%, and Brad Setser highlighted both China’s '
    'projected 31 million units of idle auto capacity and the puzzle of Asia’s massive surplus not showing up in '
    'visible US Treasury buying. No new US trade month is out yet; October remains the latest (box below).'
)
PETTIS_SUM = (
    'In a 20 December Substack essay, Pettis argued that Goldman Sachs dropping its rule of thumb that 1% faster '
    'Chinese growth lifts rest-of-world output by 0.2% reflects economists finally recognising that excess-production '
    'surpluses crowd out foreign producers rather than lifting global demand. Across his week’s posts, he traced '
    'the domestic strains behind that surplus: Bloomberg and Caixin reports of strong supply meeting weak demand, '
    'falling November fiscal revenues and six-year-low budget execution, and local governments struggling to pay '
    'salaries or rescue state firms. Replying to Pierre Yared, he explained why Beijing resists renminbi '
    'appreciation—thin-margin manufacturers rely on cheap credit and an undervalued currency, and policymakers '
    'misread the Plaza Accord as causing Japan’s lost decades. He concluded that using debt to chase unrealistic '
    'GDP growth targets is pushing China toward real debt-capacity limits, and that trade policy should aim to '
    'maximise long-run productivity growth rather than short-term consumption.'
)
PETTIS_PUSHBACK = (
    'Pettis’s balance-sheet diagnosis fits this week’s bond-market divergence: China’s record-low 1.48% 10-year '
    'yield against 4.98% in the US and 2.68% in Japan is a clear price signal of excess saving trapped behind '
    'state-directed credit and rigid growth targets. A market-oriented reader can accept that diagnosis while '
    'resisting Western tariffs or industrial policy as the cure, which risk creating new rent-seeking and taxing '
    'households at home. The cleaner fix is removing the state distortions—scrapping political GDP targets, '
    'enforcing hard budget constraints on loss-making capacity, and letting the currency float. On the US side, '
    'capital-goods deficits (47.0% of goods imports in October) still differ from debt-funded consumer deficits: '
    'even with NY Fed inflation warnings and Nvidia’s 364-day vendor financing showing real return-on-investment '
    'risk, a developed economy absorbing high-return technology looks closer to the productive foreign-capital '
    'absorption Pettis allows for developing economies—provided markets, not governments, enforce the payoff.'
)
AI = [
    ('2133743338071212488', 'Elon Musk: Grok 4.8 (1.7T) releases next week as a major step up over 4.7, followed in three to four weeks by Grok 4.9 (1.8T, looped with improved data). Most-liked AI post of the week.'),
    ('2133613460378243115', 'Anthropic launched “Claude Conjectures”, sharing the first several hundred of tens of thousands of AI-generated molecular-biology hypotheses alongside up to $100 million in grants for scientists to test them.'),
    ('2133230996388827377', 'Sundar Pichai introduced Gemini Titanium, Google’s frontier cybersecurity model built for vulnerability discovery, patching, penetration testing and reverse engineering.'),
    ('2133960979360985268', 'OpenAI released GPT-Live-1.2, a voice model that listens, speaks and sees simultaneously, adding live video, screen sharing and 15 new ChatGPT voices.'),
    ('2133656852638634030', 'Dario Amodei on Claude Conjectures: AI has reached the point where it can spot patterns across the vast biological datasets scientists have already collected.'),
    ('2133964274292982215', 'Logan Kilpatrick unveiled Gemini Helium for everyday high-volume tasks at the same API price as Gemini Hydrogen ($1.50/M input, $7/M output) with higher intelligence.'),
    ('2134671113447731499', 'Elon Musk explained that “training on your data” for Grok Bot works like Tesla FSD: focusing on failure cases to fix mistakes rather than needing millions of easy examples.'),
    ('2132706969311973501', 'The Kobeissi Letter (citing FT): Nvidia gave Amazon up to 364 days to pay for tens of billions of dollars of AI chips (and Meta 90 days), allowing 2026 revenue recognition before cash arrives.'),
]
MAC = [
    ('2134363388558102919', 'Unusual Whales: Bill Ackman warned “the market believes the Fed has made a policy mistake that will tip the U.S. economy into a recession” and urged the Fed to accept 3% inflation. Most-liked macro post.'),
    ('2133555829475348788', 'The Kobeissi Letter: the ECB raised rates 25bp to 2.75%—its third hike of 2026—and now expects 3.1% inflation in 2026 and 2027, with 2% not reached until 2029.'),
    ('2134009054074655218', 'Brad Setser: Chinese automakers will have capacity for 60.5 million light vehicles next year against 29.3 million produced—about 31 million units of idle capacity, more than Europe’s entire car-plant base.'),
    ('2132468892341600528', 'Walter Bloomberg (Reuters): Canada’s November CPI slowed sharply to 2.4% YoY from 3.1% (core 1.9%), below all major forecasts.'),
    ('2133979606419972300', 'The Kobeissi Letter: China’s 10-year bond yield hit a record low of 1.48% (-40bp in 2026), while Japan’s rose to 2.68% (+30bp) and the US 10-year surged to 4.97% (+62bp).'),
    ('2133566536615166226', 'Peter Schiff: US November import prices jumped 0.8% on the month and 9.7% on the year, fuelling doubts that projected 2027 Fed hikes will return CPI (3.7%) to 2%.'),
    ('2134377685421891595', 'Brad Setser: Asia is running a massive current-account surplus (China plus chips), yet there is no visible corresponding flow into US bonds—a major break from past cycles.'),
    ('2133757574352605620', 'Zerohedge: the Bank of Japan raised its overnight call rate to 1.50% in a 7–2 vote while still describing financial conditions as accommodative.'),
]
PETTIS = [
    ('2134598549312868412', 'Pettis (and his 20 Dec Substack): Goldman Sachs dropping its rule of thumb that Chinese growth lifts output elsewhere reflects economists finally recognising that excess-production surpluses crowd out foreign producers.'),
    ('2134518070349873582', 'Bloomberg via Pettis: China’s protracted property slump continues to stifle consumption and price wars have eroded profitability, dashing earlier optimism.'),
    ('2134173240369217653', 'Bloomberg via Pettis: local governments have less room to rescue state firms as regional officials struggle to pay salaries and settle arrears.'),
    ('2133427076892090502', 'Reply to Pierre Yared: Beijing resists substantial renminbi appreciation because policymakers misread the Plaza Accord and thin-margin exporters depend on cheap credit and an undervalued currency.'),
    ('2134529940351820038', '“The only sustainable way to boost consumption is to boost the value of goods and services produced by those consumers who are also producers... Trade policy should be about maximizing productivity growth over the longer term.”'),
    ('2133776450281144589', 'Caixin via Pettis: China’s core problem is “strong supply and weak demand”—advanced manufacturing is growing fast, but remains too small to offset property, infrastructure and consumer weakness.'),
    ('2134184753310146908', 'Caixin via Pettis: China’s fiscal revenue fell in November and 11-month budget spending hit a six-year low share of target—clashing with the need to lift the household income share.'),
    ('2134173242755609071', 'With rising debt funding low-return projects to meet political GDP targets, China is approaching real debt-capacity limits; unrealistic growth targets keep debt out of control.'),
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
        "note": "No new release this week. The September year was revised to +20,767; monthly net gain was +3,747 in October after +3,913 in September (provisional).",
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
        "value": "14,205",
        "asof": "November 2026",
        "note": "New this week in the official Immigration NZ statistics pack: down from 19,845 in October and 20,197 in September. Approvals in the first five months of 2026/27 (Jul–Nov) total 88,039.",
        "source": "Immigration NZ, Work applications decided",
        "url": "https://www.immigration.govt.nz/about-us/research-and-statistics/statistics/",
        "date": "10 Dec 2026",
        "spark": spark(series_tail(vis, "Approved, month (current FY)", 12)),
    },
]

US_TAKE = (
    'No newer month is out yet; October remains the latest full release. Capital goods were 47.0% of goods imports, '
    'up from 37.1% a year earlier and about 27% in early 2025, while consumer goods fell to 16.8% from 20.5%. '
    'Capital-goods imports were 81% higher than a year earlier, so the deficit is increasingly investment-driven, a '
    'gradient towards a US that absorbs high tech the way a developing economy absorbs foreign investment. '
    'Counter-risks: whether the AI investment pays off (this week’s FT report of Nvidia giving Amazon up to 364 days '
    'to pay for chips highlights financing strain), and whether low domestic saving and a large fiscal deficit mean '
    'foreign capital is still indirectly funding consumption. November advance goods figures are due late December '
    '(US) and the full November FT-900 on 7 January (8 January NZT).'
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
<div class="nut"><strong>Week in a nutshell.</strong> A heavy week of official NZ releases. The annual current-account deficit widened to $17.1 billion (3.7% of GDP) in the year to September, November’s monthly goods deficit was $1.3 billion as imports jumped 22%, and dairy prices fell 3.0% at the 15 December GDT auction. September-quarter GDP rose 0.3%, but real GDP per capita barely moved (+0.1%). House prices fell 3.4% on the year in November as sales slumped 19.2%, while the kiwi ended the week at 53.6 US cents after hitting a fresh 17-year low.</div>
<div class="prose">
<p>Trade and current account: Stats NZ’s September-quarter balance of payments put the seasonally adjusted quarterly current-account deficit at $4.5 billion and widened the annual deficit to $17.1 billion, or 3.7% of GDP, up from $13.6 billion (3.1% of GDP) a year earlier and 3.2% in the year to June (<a href="https://www.stats.govt.nz/information-releases/balance-of-payments-and-international-investment-position-september-2026-quarter/">Stats NZ, Balance of payments: September 2026 quarter</a>, 16 Dec 2026). The primary income deficit widened to $2.6 billion, services swung from surplus to a $167 million deficit, and New Zealand’s net international liability position widened to $180.0 billion. In goods trade, November exports rose 8.4% on a year earlier to $7.4 billion (dairy up 5.8% to $2.4 billion; China up 15%), but imports jumped 22% to $8.7 billion, leaving a monthly goods deficit of $1.3 billion (<a href="https://www.stats.govt.nz/information-releases/overseas-merchandise-trade-november-2026/">Stats NZ, Overseas merchandise trade: November 2026</a>, 18 Dec 2026; latest verified annual goods deficit was $7.5 billion to October).</p>
<p>The New Zealand dollar hit a fresh 17-year low during the week (<a href="https://www.interest.co.nz/currencies">interest.co.nz</a>, 18 Dec 2026) and ended the week at 53.6 US cents as global yields climbed—with the US 10-year Treasury reaching 4.98% alongside rate hikes from the ECB and Bank of Japan (<a href="https://www.interest.co.nz/economy">interest.co.nz</a>, 19 Dec 2026). The RBNZ’s November average rate was US$0.5538, down from US$0.5632 in October (<a href="https://www.rbnz.govt.nz/statistics/series/exchange-and-interest-rates/exchange-rates-and-the-trade-weighted-index">RBNZ B1</a>). For households, a 53.6-cent kiwi lifts the cost of the roughly 24% of consumption that is imported goods; goods import prices were already 15.6% higher in the September quarter than a year earlier (<a href="https://www.rbnz.govt.nz/statistics/series/economic-indicators/overseas-trade">RBNZ M8, from Stats NZ</a>, 2 Dec 2026), and oil logged back-to-back gains before holding late in the week.</p>
<p>Terms of trade: no new quarterly index since the September quarter’s 6.9% annual drop (<a href="https://www.stats.govt.nz/information-releases/international-trade-september-2026-quarter/">Stats NZ</a>, 2 Dec 2026), but dairy weakened again. The Global Dairy Trade Price Index fell 3.0% at Trading Event 418 to an average winning price of US$3,902/MT (Oceania prices down 3.1%, led lower by skim and whole milk powder), following a 3.6% drop at Event 417 (<a href="https://www.globaldairytrade.info/blog/behind-the-market-gdt-trading-event-418">GDT, Trading Event 418</a>, 16 Dec 2026). ANZ’s world commodity price index was last updated for November (+2.0% world, +3.8% NZD, 4 Dec 2026). In Pettis’s framework, the weak kiwi acts as a quiet transfer from importing households to exporters.</p>
<p>Productivity: real GDP rose 0.3% in the September 2026 quarter (following a revised 0.0% in June, down from 0.2%) and 1.7% over the year, but real GDP per capita rose only 0.1% in the quarter (<a href="https://www.stats.govt.nz/information-releases/gross-domestic-product-september-2026-quarter/">Stats NZ, GDP: September 2026 quarter</a>, 17 Dec 2026). Output per person remains close to the June-quarter level of $13,410 (2009/10 prices), well below the September 2022 peak of $13,718. Real gross national disposable income per capita rose 0.8%, and real household consumption rose 1.1% on the expenditure measure (+0.6% overall). On the income side, nominal GDP rose 1.3%, with gross operating surplus (+1.8%) growing twice as fast as compensation of employees (+0.9%)—a tilt towards profits over labour income.</p>
<p>Mortgages and housing: the OCR stands at 3.00% after the RBNZ’s 9 December 25bp hike, with the next decision on 10 February 2027 (<a href="https://www.rbnz.govt.nz/monetary-policy/monetary-policy-statement/monetary-policy-statements/2026/dec-12-09/monetary-policy-statement-december-2026">RBNZ MPS</a>, 9 Dec 2026). Main-bank floating rate rises (ANZ 6.54%, BNZ 6.59%, Kiwibank 6.50%, Westpac 6.64%) are taking effect for existing borrowers between 17 and 29 December (<a href="https://www.interest.co.nz/personal-finance/140832/ocr-hike-brings-quick-response-one-main-bank-which-raises-its-floating">interest.co.nz</a>, 9 Dec 2026), while about 90% of home lending is fixed; carded one-year fixed rates averaged 5.48% at end-November (<a href="https://www.rbnz.govt.nz/statistics/series/exchange-and-interest-rates/new-residential-mortgage-standard-interest-rates">RBNZ B20</a>, 7 Dec 2026), though US 10-year yields near 5% keep upward pressure on wholesale refixing costs. Housing itself softened further: REINZ reported the national median house price fell 3.4% on a year earlier to $775,000 in November, while sales slumped 19.2% to 6,173—the eighth-lowest November in 35 years (<a href="https://www.scoop.co.nz/stories/BU2612/S00174.htm">REINZ via Scoop</a>, 15 Dec 2026). Housing lending was $406.2 billion in October (+5.2% YoY, <a href="https://www.rbnz.govt.nz/statistics/series/lending-and-monetary/registered-banks-and-non-bank-lending-institutions-sector-lending">RBNZ C5</a>, 30 Nov 2026).</p>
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
    'This week brought mixed evidence. Official Immigration NZ figures show work-visa approvals fell to 14,205 in '
    'November from 19,845 in October, and REINZ reported median house prices down 3.4% on the year ($775,000) with '
    'sales down 19.2%. Yet the annual current-account deficit still widened to 3.7% of GDP ($17.1 billion) in the '
    'September quarter and November’s goods deficit was $1.3 billion as imports jumped 22%. That challenges the '
    'housing-debt channel right now: higher import costs, a $2.6 billion quarterly primary-income outflow and weaker '
    'dairy prices (GDT −3.0%) are widening the external deficit without a migration-driven housing boom. On the '
    'labour and productivity side, real GDP per capita barely moved (+0.1% in Q3) while unemployment sits at 5.7% '
    '(174,000 people), real wages are falling (−0.82pp), and employee compensation (+0.9%) grew half as fast as '
    'profits (+1.8%)—consistent with weak domestic wage pressure, though a sustained drop in visa approvals would '
    'ease migrant-hiring competition. The kiwi’s slide to 53.6 US cents remains driven by global yields rather than '
    'migration. Overall, this week doesn’t change the thesis.'
)

tracker_html = f"""
<h2>NZ labour &amp; migration tracker</h2>
<div class="nut"><strong>Thesis check: doesn’t change it (mixed signals: wider 3.7%-of-GDP current-account deficit despite falling house prices and lower November visa approvals; flat GDP per capita).</strong> {html.escape(thesis)}</div>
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
