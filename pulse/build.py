#!/usr/bin/env python3
"""Build pulse/index.html from saved X search results and official NZ series."""
import json, html, datetime, zoneinfo, pathlib

D = pathlib.Path(__file__).parent
NZ = D.parent / "nz" / "data"

def load(f):
    t = open(D / "data" / f).read()
    d = json.loads(t[t.find("{") : t.rfind("}") + 1])
    u = {x["id"]: x["username"] for x in d.get("includes", {}).get("users", [])}
    return {p["id"]: dict(p, user=u[p["author_id"]]) for p in d["data"]}

def load_nz(name):
    return json.loads((NZ / name).read_text())

POSTS = {**load("ai.txt"), **load("macro.txt"), **load("pettis.txt")}

AI_SUM = (
    'A model-and-infrastructure week that ended with a market wobble. Elon Musk’s walkthrough of the SpaceX '
    'Colossus 1 and 2 data centres and the Duke power plant was the most-liked AI post, at about 50,000 likes. '
    'Google took most of the rest. Sundar Pichai announced CellGemma, an open model that predicts how human cells '
    'react to medicines, and said Gemini 4 Neon had passed 100 trillion cumulative API tokens two weeks after '
    'launch, 50% faster than any earlier Google model. Claude arrived on Apple Watch and, through AWS AI '
    'Factories, in customers’ own data centres, and Anthropic published a follow-up study of how Claude use '
    'relates to users’ wellbeing. OpenAI launched GPT-6.2 Cyber with up to $25 million in AWS credits for security '
    'teams, and Nvidia used GTC Washington to unveil Nemotron 4 for coding agents that run for days. Markets were '
    'less enthusiastic: on 4 December reports that OpenAI is trailing its internal revenue targets (Newsquawk) and '
    'a reported delay to Nvidia’s quarterly filing hit chip stocks.'
)
MAC_SUM = (
    'Weak US jobs, hawkish central banks and a crypto rout, in the week Berkshire Hathaway announced Warren '
    'Buffett’s death (2 December NZT). A repost of his quip that he could end the deficit “in 5 minutes” was the '
    'most-liked macro post, at about 26,000 likes. US payrolls unexpectedly fell by 6,000 in November against '
    'expectations of about +90,000, and September and October were revised down by 78,000, though unemployment '
    'dipped to 4.0%. Markets still price about a 95% chance of a Fed hike on 9 December (US time), and India '
    'surprised with a 50bp hike to 6.0%. Bitcoin sold off hard and Metaplanet, the second-largest Bitcoin treasury '
    'firm, now allows itself to sell up to 15% of its holdings. Nvidia was squeezed over China: Trump said China '
    'shouldn’t get Blackwell chips, and Reuters reported $13.3 billion of Nvidia-hardware deals linked to China. '
    'Deutsche Bank noted that global chip trade now exceeds oil and gas trade. The US 10-year yield ended the week '
    'at 5.02% (interest.co.nz, 5 Dec). The US October advance trade figures show capital goods at a record 46.9% '
    'of goods imports (box below).'
)
PETTIS_SUM = (
    'Pettis’s week was about wages, demand and where surplus production goes. Quoting Yasheng Huang that Chinese '
    'household income growth lagged labour productivity “by a substantial margin,” he said that is precisely the '
    'point, as it was in the US in the 1920s and Japan in the 1970s and 1980s. On a WSJ report that US workers’ '
    'share of the economic pie is the slimmest in nearly a century, he wrote that consumption can then only keep '
    'pace with production through rising household and fiscal debt. On Bloomberg’s account of China’s chemicals '
    'build-out, where BASF’s giant plant is less than 2% of the capacity China will add by 2030, he argued the '
    'expansion is largely an economic necessity given weak household demand and employment pressures. That is why '
    'Beijing fears EU protectionism: shut out of Europe, Chinese producers would push harder into developing '
    'countries. Open economies, he added, must absorb other countries’ industrial policies far more than closed '
    'ones, and Chinese bond ETFs saw a record 117 billion yuan of outflows in November. His new Substack essay (6 '
    'December), on Mercedes’ deal to add 2.5 unpaid hours a week, says Germany has three options against China’s '
    'low unit labour costs: deindustrialise; squeeze wages and the safety net, a Kalecki paradox that exports weak '
    'demand; or intervene in its external account, which he expects it to do. On this page’s reading, not his: the '
    'US deficit is tilting towards capital goods, which differs from a debt-funded consumer binge and fits the '
    'idea of a developed economy absorbing high-tech investment, but his WSJ point is the catch. With a slim '
    'labour share and a large fiscal deficit, part of the foreign capital still ends up funding consumption. New '
    'Zealand, a small open absorber with a weak currency, is the kind of economy that takes the overflow.'
)
PETTIS_PUSHBACK = (
    'Pettis expects Germany to choose external intervention. A market-oriented reader can accept his Kalecki '
    'point, that wage suppression everywhere is self-defeating, and still note that much of Germany’s cost gap is '
    'state-made: expensive energy after the nuclear exit, heavy taxes on labour and slow permitting. Cutting those '
    'costs improves competitiveness without cutting take-home pay, and it avoids tariffs that tax German consumers '
    'and invite retaliation. Likewise, the low US labour share he cites partly reflects a capital-intensive AI '
    'build-out. If that investment pays off, the gains can reach workers through productivity, wages and their '
    'pension savings without new redistribution. The freer fix for China’s surplus is still to press Beijing to '
    'let household incomes, the renminbi and interest rates rise, rather than to start a cascade of border '
    'measures.'
)
AI = [
    ('2129280423226380508', 'Elon Musk toured the SpaceX Colossus 1 and 2 data centres and the Duke power plant, praising the crews for “setting world speed records.” The most-liked AI post of the week.'),
    ('2127810568619012413', 'Sundar Pichai: Google’s new open model CellGemma predicts how human cells react to medicines, after 1M+ simulations across nearly 20,000 genes and 15,000 small molecules, to speed up cancer research.'),
    ('2129009868380279120', 'Pichai: Gemini 4 Neon crossed 100 trillion cumulative API tokens two weeks after launch, 50% faster than any earlier Google model, and Antigravity daily users are up more than 60%.'),
    ('2128507514912407674', 'Claude is now on Apple Watch: start a voice conversation from your wrist, on all plans.'),
    ('2128280613883162826', 'Claude can now run on premises through AWS AI Factories, so prompts and outputs stay in an organisation’s own data centres.'),
    ('2127923202923860274', 'OpenAI launched GPT-6.2 Cyber, a model with “unprecedented cybersecurity capabilities,” and is funding up to $25 million in AWS credits for security teams in essential services.'),
    ('2127886337613427117', 'Nvidia introduced Nemotron 4 at GTC Washington, for long-running coding agents that work for days, “and soon, weeks.”'),
    ('2128191064435802542', 'Anthropic surveyed about 2,000 Claude users on life satisfaction, capabilities and relationships, then followed up with about 600 of them six months later, to see how AI use relates to wellbeing.'),
]
MAC = [
    ('2128198009913782693', 'After Warren Buffett’s death, Unusual Whales reposted his line that he could end the deficit “in 5 minutes” by making Congress ineligible for re-election whenever the deficit exceeds 3% of GDP. The most-liked macro post.'),
    ('2128845448265990201', 'The Kobeissi Letter: gold and silver rose after the US economy unexpectedly lost 6,000 jobs in November.'),
    ('2128694130708766971', 'Watcher Guru: Metaplanet, the second-largest Bitcoin treasury company, now allows itself to sell 15% of its holdings and dropped its plan to hold 100,000 Bitcoin by year-end.'),
    ('2127738733873029526', 'Deutsche Bank: global chip trade now exceeds oil and gas trade, but a “chip-dollar” riding on volatile tech stocks is riskier than the petrodollar.'),
    ('2127155242198356080', 'Trump said China should not have access to Nvidia’s Blackwell AI chips.'),
    ('2127676387167261118', 'Reuters found $13.3 billion of contracts and transactions involving Megaspeed and advanced Nvidia AI hardware, including deals with an Alibaba subsidiary.'),
    ('2128846766728524095', 'Despite the jobs miss, with September and October revised down by 78,000, markets still priced about a 95% chance of a Fed hike on 9 December.'),
    ('2129455767292141610', 'Mohamed El-Erian: in the week the world lost Warren Buffett, markets also dealt with Nvidia uncertainty, crypto contagion, a disappointing jobs report and widening emerging-market divergence.'),
]
PETTIS = [
    ('2128869831885930680', 'Quoting Yasheng Huang that Chinese household income growth lagged labour productivity “by a substantial margin,” Pettis wrote that this is precisely the point, as it was in the US in the 1920s and Japan in the 1970s and 1980s.'),
    ('2128398043330560012', 'On a WSJ report that US workers get the slimmest slice of the economic pie in nearly a century: then only rising household and fiscal debt can keep consumption growing fast enough to absorb production.'),
    ('2128818589465743807', 'Bloomberg: BASF’s giant China plant amounts to less than 2% of the comparable capacity China will add in the six years to 2030.'),
    ('2128818591625773207', 'Pettis: this is not an industrial strategy Beijing can simply drop; with weak household demand and employment pressures, it is largely an economic necessity.'),
    ('2128818593995669740', 'So Beijing fears EU protectionism: shut out of Europe, Chinese producers would have to find other outlets, putting enormous pressure on developing countries.'),
    ('2128751876590235682', 'On calls to avoid an EU–China “industrial policy arms race”: countries don’t have equal capacity to run industrial policy.'),
    ('2128751878729261220', 'Economies with open external accounts must absorb and accommodate the imbalances created by other countries’ industrial policies far more than closed ones.'),
    ('2128811330975244431', 'Bloomberg via Pettis: Chinese fixed-income ETFs had record withdrawals of 117 billion yuan in November, ending nine months of inflows.'),
    ('2129565285460115705', 'His latest Substack essay, on Mercedes’ deal for 2.5 extra unpaid hours a week: Germany is uncompetitive against China mainly because of far higher unit labour costs, leaving it three options.'),
]

def fmt(n):
    return f"{n/1e6:.1f}M" if n >= 1e6 else f"{n/1e3:.1f}K" if n >= 1e3 else str(n)

def card(pid, take):
    p = POSTS[pid]
    m = p["public_metrics"]
    d = datetime.datetime.fromisoformat(p["created_at"].replace("Z", "+00:00")).astimezone(
        zoneinfo.ZoneInfo("Pacific/Auckland")
    )
    url = f"https://x.com/{p['user']}/status/{pid}"
    return (
        f'<article><div class="meta"><a href="https://x.com/{p["user"]}">@{p["user"]}</a> · {d:%-d %b}</div>'
        f"<p>{html.escape(take)}</p><div class=\"eng\">♥ {fmt(m['like_count'])} · ⟲ {fmt(m['retweet_count'])}"
        f"{' · 👁 ' + fmt(m['impression_count']) if m.get('impression_count') else ''} · "
        f'<a href="{url}">View post →</a></div></article>'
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
        "value": "+22,600",
        "asof": "Year to September 2026",
        "note": "Up from +9,900 in the September 2025 year: a net gain of 60,400 non-New Zealand citizens offset a net loss of 37,800 New Zealand citizens. Latest monthly gain: +3,509 in September (provisional). No new release this week; October figures are due on 10 December.",
        "source": "Stats NZ, International migration: September 2026",
        "url": "https://www.stats.govt.nz/information-releases/international-migration-september-2026/",
        "date": "12 Nov 2026",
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
        "note": "Slightly down from 20,109 in October 2025; September was 20,199. 202,719 work visas were approved in the 12 months to October, up 5.9% on a year earlier. November figures are not out yet. The trend line shows the official monthly series to September.",
        "source": "Immigration NZ data, reported by interest.co.nz",
        "url": "https://www.interest.co.nz/economy/141112/almost-4700-residence-visas-and-20000-work-visas-approved-october-while-overseas",
        "date": "Nov 2026 (official INZ table to Sep 2026)",
        "spark": spark(series_tail(vis, "Approved, month (current FY)", 12)),
    },
]

US_TAKE = (
    'The mix is shifting clearly towards capital goods: their share of goods imports has risen from about 27% in '
    'early 2025 to 46.9%, a gradient rather than a jump, while consumer goods slipped to 16.8%. That fits the idea '
    'of the US absorbing AI hardware the way a developing economy absorbs foreign investment. Two caveats: the '
    'payoff is unproven (this week’s reports on OpenAI’s revenue shortfall), and with a large federal deficit and '
    'a slim labour share, foreign capital is still indirectly funding consumption. Advance figures; the full '
    'October release is due 8 December (US).'
)

us = json.loads((D / "data" / "us_enduse.json").read_text())
_u = us["series"]; _l = _u[-1]; _y = next(x for x in _u if x["month"] == f"{int(_l['month'][:4]) - 1}{_l['month'][4:]}")
_mn = lambda m: datetime.date(int(m[:4]), int(m[5:]), 1).strftime("%B %Y")
us_html = f"""
<div class="push"><strong>US deficit: capital vs consumer goods ({_mn(_l['month'])}, advance).</strong>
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
<div class="nut"><strong>Week in a nutshell.</strong> The kiwi slid to a fresh 17-year low of about US$0.538, down 0.8 cents on the week, with the TWI-5 at 58.3. September-quarter trade figures showed import prices 15.6% higher than a year earlier, against 7.6% for export prices. Dairy prices fell 3.6% at the 1 December auction, but ANZ’s commodity index rose 3.8% in NZ-dollar terms in November. Bank economists expect the OCR to rise to 3.00% on Wednesday 9 December, while fixed mortgage rates have barely moved.</div>
<div class="prose">
<p>Trade: Stats NZ’s September-quarter figures, out on 2 December, put exports of goods and services at $27.7 billion, up 8.8% on a year earlier, and imports at $34.9 billion, up 14%, a quarterly deficit of about $7.2 billion (our arithmetic). Goods imports rose 17% to $25.1 billion and goods exports 11% to $19.6 billion (<a href="https://www.stats.govt.nz/information-releases/international-trade-september-2026-quarter/">Stats NZ, International trade: September 2026 quarter</a>, 2 Dec 2026). Monthly goods trade is unchanged since last week: the annual goods deficit to October was $7.5 billion, up from $2.3 billion a year earlier (<a href="https://www.stats.govt.nz/information-releases/overseas-merchandise-trade-october-2026/">Stats NZ, Overseas merchandise trade: October 2026</a>, 19 Nov 2026). The latest current-account figure is still a deficit of 3.2% of GDP in the year to June; September-quarter balance of payments figures are due in December (<a href="https://www.stats.govt.nz/information-releases/balance-of-payments-and-international-investment-position-june-2026-quarter/">Balance of payments, June 2026 quarter</a>, 16 Sep 2026).</p>
<p>The New Zealand dollar ended the week at just over US$0.538, down 0.8 cents on the week and at a 17-year low, with the TWI-5 at 58.3 (down 0.7), 81.7 Australian cents and just under 49.7 euro cents (<a href="https://www.interest.co.nz/economy/141344/us-job-data-weak-compounding-tech-dump-us-consumer-sentiment-improves-slightly">interest.co.nz weekend briefing</a>, 5 Dec 2026). As Prime Terminal put it, traders are sure the RBNZ will hike next week and the kiwi keeps falling anyway (<a href="https://x.com/primeterminalx/status/2127727473383104704">Prime Terminal on X</a>, 2 Dec 2026). For households, the weak kiwi raises the cost of the roughly 24% of consumption that is imported goods. Import prices for goods were 15.6% higher in the September quarter than a year earlier, and 0.9% higher than in the June quarter, after the oil-driven 13.7% jump (<a href="https://www.rbnz.govt.nz/statistics/series/economic-indicators/overseas-trade">RBNZ M8, from Stats NZ</a>, 2 Dec 2026). The October price data still show the squeeze: petrol up 38.0% and diesel 71.2% on the year, and electricity up 9.4% (<a href="https://www.stats.govt.nz/information-releases/selected-price-indexes-october-2026/">Stats NZ, Selected price indexes: October 2026</a>, 17 Nov 2026). November’s figures are due mid-December.</p>
<p>Terms of trade: goods export prices rose 1.0% in the September quarter and import prices 0.8%, so the goods terms of trade edged up 0.2%; services terms of trade fell 2.2% (<a href="https://www.stats.govt.nz/information-releases/international-trade-september-2026-quarter/">Stats NZ</a>, 2 Dec 2026). On the year, export prices were up 7.6% against 15.6% for import prices, which leaves the goods terms of trade about 7% lower than a year earlier (our arithmetic from <a href="https://www.rbnz.govt.nz/statistics/series/economic-indicators/overseas-trade">RBNZ M8</a>). Dairy turned down this week. The GDT price index fell 3.6% on 1 December, its first fall since September, to an average US$4,020 a tonne. Whole milk powder fell 5.2% and butter 6.1%, while cheddar rose 4.1% (<a href="https://www.globaldairytrade.info/blog/behind-the-market-gdt-trading-event-417">GDT, Trading Event 417</a>, 2 Dec 2026; <a href="https://www.businessdesk.co.nz/primary-sector/global-dairy-trade-auction-suffers-first-decline-since-september/PR6F25CQOZCA3MG2OTLJCMFC64/">BusinessDesk</a>, 1 Dec 2026). The next auction is on 15 December. ANZ’s world commodity price index rose 2.0% in November, led by beef, whole milk powder and skim milk powder, and was 5.7% higher on the year. In NZ-dollar terms it rose 3.8% in the month and 7.4% on the year, because the kiwi fell (<a href="https://www.interest.co.nz/economy/141338/review-things-you-need-know-you-sign-friday-td-rate-offers-stir-card-activity-rise">interest.co.nz</a>, 4 Dec 2026). In Pettis’s terms, the weak currency is a quiet transfer from importing households to exporters.</p>
<p>There are no new productivity figures. Real GDP per person was $13,410 in the June 2026 quarter (2009/10 prices), up 0.08% on the quarter and still below the September 2022 peak of $13,718 (<a href="https://www.stats.govt.nz/information-releases/gross-domestic-product-june-2026-quarter/">Stats NZ, GDP: June 2026 quarter</a>, 17 Sep 2026). September-quarter GDP is due in December.</p>
<p>Mortgages: the OCR is 2.75%, and the next decision, with a Monetary Policy Statement, is on Wednesday 9 December at 2pm (<a href="https://www.rbnz.govt.nz/news-and-events/events/2026/december/monetary-policy-statement-and-ocr-december-2026">RBNZ</a>). ANZ expects “a 25bp hike to round out the year” (<a href="https://www.anz.co.nz/content/dam/anzconz/documents/economics-and-market-research/2026/ANZ-RBNZ-MPS-Preview-20261201.pdf">ANZ MPS preview</a>, 1 Dec 2026), and bank economists are urging the Reserve Bank to “get it done” with a pre-Christmas hike to 3% (<a href="https://www.interest.co.nz/economy/141321/hawkish-tidings-bank-economists-urge-rbnz-get-it-done-pre-christmas-ocr-hike-3">interest.co.nz</a>). They are split on how far rates go after that (<a href="https://www.mpamag.com/nz/mortgage-industry/market-updates/banks-tip-december-ocr-hike-but-split-on-how-far-rates-go-next/599225">NZ Adviser</a>). ASB’s revised outlook leaves more time between hikes, but persistent inflation risks leave room for borrowing costs to rise further than expected (<a href="https://x.com/NZ_Adviser/status/2128673138514755786">NZ Adviser on X</a>, 4 Dec 2026). Fixed rates have barely moved. ANZ trimmed its four- and five-year rates to match rivals (<a href="https://www.interest.co.nz/personal-finance/141295/dull-tight-and-timid-residential-real-estate-market-competition-mortgage">interest.co.nz</a>, early Dec 2026), and Westpac scrapped its separate special and standard fixed rates (<a href="https://x.com/NZ_Adviser/status/2128642940364853371">NZ Adviser on X</a>, 4 Dec 2026). An OCR hike would hit floating-rate borrowers first. Borrowers refixing now face one-year specials around 4.99% (<a href="https://www.1news.co.nz/2026/11/12/major-bank-lowers-some-mortgage-rates/">1News</a>, 12 Nov 2026) and carded rates of 6.43% floating and 5.54% for one year (<a href="https://www.rbnz.govt.nz/statistics/series/exchange-and-interest-rates/new-residential-mortgage-standard-interest-rates">RBNZ B20</a>, 6 Nov 2026). Credit is growing slowly. Housing lending rose 0.4% in October to $406.2 billion (<a href="https://www.rbnz.govt.nz/-/media/project/sites/rbnz/files/statistics/series/c/c5/2026/sector-lending-summary-banks-and-nblis-october-2026.pdf">RBNZ C5 summary</a>, Oct 2026), and new mortgage commitments fell 4.9% to $7.2 billion (<a href="https://www.rbnz.govt.nz/-/media/project/sites/rbnz/files/statistics/series/shared/c30-31-32/2026/lvr-new-commitments-key-points-october-2026.pdf">RBNZ LVR new commitments</a>, Oct 2026). High-LVR lending was up 6.1% on the year, driven by existing owner-occupiers, while investor borrowing fell 29% (<a href="https://x.com/NZ_Adviser/status/2127614662799683966">NZ Adviser on X</a>, 1 Dec 2026). House prices were still slipping in the latest REINZ data, down 2.1% on the year in October (<a href="https://www.reinz.co.nz/Web/Web/News/News-Articles/Market-updates/Regional_price_strength_stands_out_as_October_sales_pace_slows.aspx">REINZ</a>, 13 Nov 2026), and November’s figures are due mid-December.</p>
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
    'There were no new migration or labour-market figures this week. Net migration of +22,600 in the year to '
    'September stands until the October release on 10 December. Unemployment is 5.7% (174,000 people), and real '
    'hourly earnings are falling: QES +2.89% against CPI of 3.71%. Immigration NZ approved 19,845 work visas in '
    'October and 202,719 over the year, up 5.9%, so employers’ access to migrant labour hasn’t slowed while '
    'joblessness sits at an 11-year high, which still supports the labour half of the thesis. On the housing half, '
    'the new RBNZ data show housing lending up only 0.4% in October to $406.2 billion, new mortgage commitments '
    'down 4.9% and investor borrowing down 29% on the year. Modest migration alongside slow credit growth and '
    'falling house prices fits the thesis but doesn’t test it. The currency link still isn’t visible: the kiwi’s '
    'slide to a 17-year low reflects the strong US dollar and global risk-off moves rather than migration. '
    'Overall, this week doesn’t change the thesis.'
)

tracker_html = f"""
<h2>NZ labour &amp; migration tracker</h2>
<div class="nut"><strong>Thesis check: doesn’t change it (no new migration or labour data; housing credit still growing slowly, and the kiwi’s slide is driven by global factors).</strong> {html.escape(thesis)}</div>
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
