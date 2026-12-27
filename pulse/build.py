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
    'A holiday week in which the biggest AI posts were about capability and who should govern it. '
    'Elon Musk had the most-liked AI post (about 61,300 likes), saying xAI chose the 1.8T looped model for Grok 4.8 '
    'because it “far outperformed” the 1.7T unlooped one, with at least a beta due shortly after Christmas and a '
    '3.6T looped model about 20 days from finishing training. Sam Altman (about 54,100 likes) called this “an urgent '
    'moment for AI”, said models are now smarter than people in some important ways, and proposed a US federal agency '
    'to set shared safety standards and capability limits for the most advanced systems. Musk also said the SpaceX '
    'team has improved the power usage of training compute with each successive run. Product launches continued: '
    'Anthropic opened Claude 3D Builds in beta and let Claude save site logins for approved sign-ins, OpenAI showed '
    'work made with GPT-Ada (a Voyager model) and improved sound generation in ChatGPT and Codex, and Mistral launched '
    'Mistral Discovery, an open research team for AI in science.'
)
MAC_SUM = (
    'A thin holiday week for data, dominated by politics, household strain and sovereign debt. The most-liked macro '
    'post (about 13,100 likes) listed Argentina and France as the countries currently in recession, after Argentina’s '
    'economy entered one. President Trump said the Fed is a bigger “problem” than China (about 6,600 likes), while '
    'Treasury Secretary Scott Bessent said the US and China extended their trade truce by six months to 10 July 2027, '
    'keeping higher US tariffs and Chinese rare-earth measures suspended. US households looked squeezed: Gallup’s '
    'inflation-adjusted average planned Christmas gift budget fell to $1,011 from about $1,700 in 1999, US electricity '
    'rates are up 43% since 2020, and a Johns Hopkins economist said this may be the most expensive December in at '
    'least 20 years, blaming the Iran war and tariffs. The richest 0.1% of US households hold 15.1% of all wealth, the '
    'highest since 1989, and France’s public debt hit a record €3.63 trillion (119.6% of GDP). JPMorgan’s David Kelly '
    'warned that US business investment at 15% of GDP, a level topped only in 1981–82, has often preceded recessions. '
    'No new US trade month is out yet; October remains the latest (box below).'
)
PETTIS_SUM = (
    'Pettis published no new long-form essay this week (his latest Substack, on 20 December, argued that economists '
    'increasingly see China’s surpluses as crowding out foreign producers), but his posts kept returning to who pays '
    'for China’s growth model. His most-liked post (409 likes) noted that China is set to collect record individual '
    'income taxes of about Rmb2tn, roughly 1.4% of GDP, by targeting unpaid taxes of the rich. He pointed to Japan’s '
    'public capital stock at 118% of GDP, much of it bubble-era “white elephant” infrastructure, as the classic case of '
    'investment that does not earn its cost, and to village and township bank closures nearing the total of the past '
    'four years, which he reads as consolidation rather than a clean-up. He was sceptical that Beijing will bear the '
    'cost of regulating solar and lithium-battery capacity, or that promised 2027 fiscal support will finally lift '
    'domestic demand, and he cited a Party School economist arguing that more production will not fix a distribution '
    'tilted towards investment and the state over family incomes. On the US, he noted record 2026 buybacks funded by '
    'AI-investment proceeds while challenging the idea that the US deficit reflects a need to import capital. Notably '
    'for the capital-goods question, he observed that Thailand’s record trade deficit looked driven by capital-goods '
    'imports (up 93% on a year earlier) and raw materials.'
)
PETTIS_PUSHBACK = (
    'Pettis’s lens fits much of this week: record French debt (119.6% of GDP), wealth concentrated in the top 0.1% of '
    'US households (15.1%), and squeezed US holiday budgets all point to debt and distribution rather than trade '
    'balances alone. But his preferred remedies lean on the state redistributing income. A market-oriented reader would '
    'note that China’s pathologies he describes—local-government rescues, soft budget constraints and capacity '
    'built to meet political targets—are themselves state-created, so the cleaner fix is hard budget constraints, '
    'market pricing of credit and a floating currency rather than new controls. On investment, capital-goods deficits '
    'differ from debt-funded consumer deficits: October’s US capital-goods share of goods imports was 47.0%, against '
    '16.8% for consumer goods, and Pettis’s own note that Thailand’s record deficit was driven by capital-goods imports '
    'shows the distinction matters. A developed economy absorbing high-return technology can resemble a developing '
    'one absorbing foreign capital productively, as a gradient—though JPMorgan’s warning that investment booms often '
    'precede recessions, and record buybacks, are reminders that the payoff is not guaranteed and that returns may '
    'flow to shareholders rather than wages.'
)
AI = [
    ('2136222634945790377', 'Elon Musk: xAI chose the 1.8T looped model for Grok 4.8 because it “far outperformed” the 1.7T unlooped model; it is in RL, with at least a beta shortly after Christmas, while a 3.6T looped model is about 20 days from finishing training. Most-liked AI post of the week.'),
    ('2135841878721589325', 'Sam Altman: “an urgent moment for AI”—models are now smarter than people in some important ways—and OpenAI proposes a US federal agency to set shared safety standards and capability limits for the most advanced systems while ensuring broad access.'),
    ('2136610716605878511', 'Elon Musk: the SpaceX team has significantly improved the power usage of training compute with each successive training run.'),
    ('2135497794446372898', 'Anthropic opened Claude 3D Builds in beta: describe an object, test it in a simulation, then print or build it.'),
    ('2135793003688288338', 'OpenAI showcased work created collaboratively by humans and GPT-Ada, one of its Voyager models.'),
    ('2135411818650534072', 'Mistral launched Mistral Discovery, an open research team to build AI that accelerates science, criticising how a handful of AI companies decide which scientists get frontier AI.'),
    ('2135893530501685493', 'OpenAI improved sound generation in ChatGPT and Codex, producing layered audio effects, ambience, music and speech in stereo.'),
    ('2135407515081064800', 'Anthropic: Claude can now save logins for sites users approve, signing in to continue tasks; rolling out in beta on Pro, Max and Ultra plans in the US.'),
]
MAC = [
    ('2135847144712179943', 'The Spectator Index: Argentina and France are the countries currently in recession. Most-liked macro post of the week.'),
    ('2135882884821192821', 'The Kobeissi Letter: President Trump says the Fed is a bigger “problem” than China.'),
    ('2136124624614121521', 'Unusual Whales (Gallup): after inflation, the average planned Christmas gift budget has fallen from about $1,700 in 1999 to $1,011 this year.'),
    ('2136507513885327457', 'Unusual Whales: US electricity rates have risen 43% since 2020 (Fortune); residential prices are up 10.9% from 2024 to 2026 (EIA).'),
    ('2136104105152299404', 'Unusual Whales (WSJ): the richest 0.1% of US households, about 137,000 families, hold 15.1% of all wealth, the highest since Fed data began in 1989.'),
    ('2136773121927680271', 'The Spectator Index: France’s public debt rose to a record €3.63 trillion, 119.6% of GDP, the biggest share since 1946.'),
    ('2136598110847799517', 'Unusual Whales: a Johns Hopkins economist says Americans may be living through the most expensive December in at least 20 years, blaming the Iran war and tariffs for higher fuel, airfare and grocery prices.'),
    ('2136098821100724421', 'Unusual Whales: JPMorgan’s David Kelly warns 11 of the last 12 US recessions were preceded by or coincided with a spike in business investment, which just hit 15% of GDP, topped only in 1981–82.'),
    ('2135847975675171054', 'Walter Bloomberg: the US and China extended their trade truce to 10 July 2027, keeping higher US tariffs and Chinese rare-earth measures suspended, according to Treasury Secretary Scott Bessent.'),
]
PETTIS = [
    ('2136712125481406744', 'FT via Pettis: China is set to collect record individual income taxes of about Rmb2tn this year (roughly 1.4% of GDP) after targeting the rich for unpaid taxes. Most-liked Pettis post of the week.'),
    ('2137063604742459416', 'FT via Pettis: Japan’s public capital stock is valued at 118% of GDP, the highest in the world, with many bubble-era projects seen even at the time as wasteful—his benchmark for investment that fails to earn its cost.'),
    ('2136778240903856566', 'Pettis: China’s reform era ended in the early 2010s, and the “postreform era” under Xi Jinping carries pathologies including overcapacity.'),
    ('2137070674283995235', 'Bloomberg via Pettis: China plans to regulate solar and lithium-battery capacity next year to tackle “disorderly” competition; Pettis asks whether Beijing is willing to bear the costs this time.'),
    ('2137067880659427798', 'FT via Pettis: US companies bought back shares at a record pace in 2026, with chipmakers and engineering firms pouring AI-investment proceeds into their own stock; he pushes back on the claim that the US deficit reflects a need for foreign capital.'),
    ('2136704024917475634', 'Yicai via Pettis: closures of Chinese village and township banks this year nearly match the past four years combined; he reads it as consolidation rather than a conventional clean-up.'),
    ('2136707857454383170', 'Caixin via Pettis: China plans more fiscal spending in 2027 to stimulate domestic demand; Pettis notes similar promises recur while domestic demand stays weak.'),
    ('2136321509543313900', 'Pettis: Thailand’s trade deficit hit an all-time high for a second straight month, apparently driven by capital-goods imports (up 93% year on year in November) and raw materials (up 65.5%)—a deficit of a different kind from one funding consumption.'),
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
        "note": "No new release this week. Down from 19,845 in October and 20,197 in September. Approvals in the first five months of 2026/27 (Jul–Nov) total 88,039.",
        "source": "Immigration NZ, Work applications decided",
        "url": "https://www.immigration.govt.nz/about-us/research-and-statistics/statistics/",
        "date": "10 Dec 2026",
        "spark": spark(series_tail(vis, "Approved, month (current FY)", 12)),
    },
]

US_TAKE = (
    'No newer month is out yet: the Census advance goods indicators for November are scheduled for 28 December (US), '
    '29 December NZT, and the full November FT-900 on 7 January (8 January NZT). October remains the latest full release. '
    'Capital goods were 47.0% of goods imports, up from 37.1% a year earlier, while consumer goods fell to 16.8% from '
    '20.5%, so the deficit is increasingly investment-driven—a gradient towards a US that absorbs high tech the way a '
    'developing economy absorbs foreign investment. Counter-risks: whether the AI investment pays off (this week '
    'JPMorgan’s David Kelly noted business investment at 15% of GDP has often preceded recessions, and Pettis '
    'highlighted record buybacks funded by AI-investment proceeds), and whether low household saving and large fiscal '
    'deficits mean foreign capital is still indirectly funding consumption.'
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
<div class="nut"><strong>Week in a nutshell.</strong> A quiet Christmas week with no new major Stats NZ releases since the 21 December update. The annual current-account deficit widened to $17.1 billion (3.7% of GDP) in the year to September, November’s monthly goods deficit was $1.3 billion as imports jumped 22%, and dairy prices fell 3.0% at the 15 December GDT auction. September-quarter GDP rose 0.3%, but real GDP per capita barely moved (+0.1%). House prices fell 3.4% on the year in November as sales slumped 19.2%, while the kiwi was at 53.9 US cents on 23 December after hitting a fresh 17-year low the previous week.</div>
<div class="prose">
<p>Trade and current account: Stats NZ’s September-quarter balance of payments put the seasonally adjusted quarterly current-account deficit at $4.5 billion and widened the annual deficit to $17.1 billion, or 3.7% of GDP, up from $13.6 billion (3.1% of GDP) a year earlier and 3.2% in the year to June (<a href="https://www.stats.govt.nz/information-releases/balance-of-payments-and-international-investment-position-september-2026-quarter/">Stats NZ, Balance of payments: September 2026 quarter</a>, 16 Dec 2026). The primary income deficit widened to $2.6 billion, services swung from surplus to a $167 million deficit, and New Zealand’s net international liability position widened to $180.0 billion. In goods trade, November exports rose 8.4% on a year earlier to $7.4 billion (dairy up 5.8% to $2.4 billion; China up 15%), but imports jumped 22% to $8.7 billion, leaving a monthly goods deficit of $1.3 billion (<a href="https://www.stats.govt.nz/information-releases/overseas-merchandise-trade-november-2026/">Stats NZ, Overseas merchandise trade: November 2026</a>, 18 Dec 2026; latest verified annual goods deficit was $7.5 billion to October).</p>
<p>The New Zealand dollar hit a fresh 17-year low in the week to 19 December (<a href="https://www.interest.co.nz/currencies">interest.co.nz</a>, 18 Dec 2026) and ended the week at 53.6 US cents as global yields climbed—with the US 10-year Treasury reaching 4.98% alongside rate hikes from the ECB and Bank of Japan (<a href="https://www.interest.co.nz/economy">interest.co.nz</a>, 19 Dec 2026). The latest daily reading in the site’s RBNZ data is US$0.5389 on 23 December, with the trade-weighted index at 62.7 (<a href="https://www.rbnz.govt.nz/statistics/series/exchange-and-interest-rates/exchange-rates-and-the-trade-weighted-index">RBNZ B1</a>); the November average was US$0.5538, down from US$0.5632 in October. For households, a kiwi near 53.9 US cents lifts the cost of the roughly 24% of consumption that is imported goods; goods import prices were already 15.6% higher in the September quarter than a year earlier (<a href="https://www.rbnz.govt.nz/statistics/series/economic-indicators/overseas-trade">RBNZ M8, from Stats NZ</a>, 2 Dec 2026).</p>
<p>Terms of trade: no new quarterly index since the September quarter’s 6.9% annual drop (<a href="https://www.stats.govt.nz/information-releases/international-trade-september-2026-quarter/">Stats NZ</a>, 2 Dec 2026), but dairy weakened again. The Global Dairy Trade Price Index fell 3.0% at Trading Event 418 to an average winning price of US$3,902/MT (Oceania prices down 3.1%, led lower by skim and whole milk powder), following a 3.6% drop at Event 417 (<a href="https://www.globaldairytrade.info/blog/behind-the-market-gdt-trading-event-418">GDT, Trading Event 418</a>, 16 Dec 2026). ANZ’s world commodity price index was last updated for November (+2.0% world, +3.8% NZD, 4 Dec 2026). In Pettis’s framework, the weak kiwi acts as a quiet transfer from importing households to exporters.</p>
<p>Productivity: real GDP rose 0.3% in the September 2026 quarter (following a revised 0.0% in June, down from 0.2%) and 1.7% over the year, but real GDP per capita rose only 0.1% in the quarter (<a href="https://www.stats.govt.nz/information-releases/gross-domestic-product-september-2026-quarter/">Stats NZ, GDP: September 2026 quarter</a>, 17 Dec 2026). Output per person remains close to the June-quarter level of $13,410 (2009/10 prices), well below the September 2022 peak of $13,718. Real gross national disposable income per capita rose 0.8%, and real household consumption rose 1.1% on the expenditure measure (+0.6% overall). On the income side, nominal GDP rose 1.3%, with gross operating surplus (+1.8%) growing twice as fast as compensation of employees (+0.9%)—a tilt towards profits over labour income.</p>
<p>Mortgages and housing: the OCR stands at 3.00% after the RBNZ’s 9 December 25bp hike, with the next decision on 10 February 2027 (<a href="https://www.rbnz.govt.nz/monetary-policy/monetary-policy-statement/monetary-policy-statements/2026/dec-12-09/monetary-policy-statement-december-2026">RBNZ MPS</a>, 9 Dec 2026). Main-bank floating rate rises (ANZ 6.54%, BNZ 6.59%, Kiwibank 6.50%, Westpac 6.64%) are taking effect for existing borrowers between 17 and 29 December (<a href="https://www.interest.co.nz/personal-finance/140832/ocr-hike-brings-quick-response-one-main-bank-which-raises-its-floating">interest.co.nz</a>, 9 Dec 2026), while about 90% of home lending is fixed; carded one-year fixed rates averaged 5.48% at end-November (<a href="https://www.rbnz.govt.nz/statistics/series/exchange-and-interest-rates/new-residential-mortgage-standard-interest-rates">RBNZ B20</a>, 7 Dec 2026), though US 10-year yields near 5% keep upward pressure on wholesale refixing costs. Housing itself softened further: REINZ reported the national median house price fell 3.4% on a year earlier to $775,000 in November, while sales slumped 19.2% to 6,173—the eighth-lowest November in 35 years (<a href="https://www.scoop.co.nz/stories/BU2612/S00174.htm">REINZ via Scoop</a>, 15 Dec 2026). Housing lending rose to $407.8 billion in November, up 5.0% on a year earlier (<a href="https://www.rbnz.govt.nz/statistics/series/lending-and-monetary/registered-banks-and-non-bank-lending-institutions-sector-lending">RBNZ C5</a>, 23 Dec 2026).</p>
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
    'No new migration, labour-market or wage data came out in this quiet Christmas week, so the latest readings stand: '
    'annual net migration of +22,501 in the year to October (provisional), unemployment at 5.7% (174,000 people) in the '
    'September quarter, and real average hourly earnings down 0.82pp against CPI. November work-visa approvals fell to '
    '14,205 from 19,845 in October, which fits the slowing-migration part of the thesis, but annual net migration was '
    'still rising through October. The one fresh figure, RBNZ housing lending, rose to $407.8 billion in November '
    '(+5.0% on a year earlier), so mortgage debt is still growing even as REINZ reported November median house prices '
    'down 3.4% on the year. With the annual current-account deficit at 3.7% of GDP and the kiwi near 53.9 US cents, '
    'driven more by global yields than by migration, this week’s evidence is thin and mixed. Overall, this week doesn’t '
    'change the thesis.'
)

tracker_html = f"""
<h2>NZ labour &amp; migration tracker</h2>
<div class="nut"><strong>Thesis check: doesn’t change it (no new migration or labour data this week; November housing lending still up 5.0% on the year).</strong> {html.escape(thesis)}</div>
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
