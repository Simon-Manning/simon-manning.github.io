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
    "A builders’ week rather than a launch week. Elon Musk’s advice on Grok Bots was the most-liked AI post, at "
    "about 67,000 likes: give bots specialised roles, like a human company, with a manager bot coordinating them, "
    "because one overloaded bot “will start dropping some of the balls.” He also said Grok Bot picks whichever "
    "model does a task best, calling Gemini’s Neon “particularly promising” and Opus “excellent in most cases.” "
    "Anthropic described moving its Messages API from Python to Rust, using teams of Claude agents to find and fix "
    "differences between the old and new services, and Claude’s account showcased two weeks of Claude Fable 5.2. "
    "Google’s Logan Kilpatrick said Gemini 4 Neon usage is climbing steeply. OpenAI began testing Private Inference "
    "with a small group of business customers, and Reuters reported that OpenAI is countersuing Apple over trade "
    "secrets. Demis Hassabis backed a “hall monitor” AI to keep swarms of agents within bounds, and Bloomberg noted "
    "that Anthropic’s shares ended the week above their $83 IPO price."
)
MAC_SUM = (
    "A relief rally with cracks underneath. Wall Street rose about 2% in Thanksgiving week (S&P 500 +1.9%, Nasdaq "
    "+2.0%), Shanghai gained 2.9% as Beijing promised support for equities, and the ASX 200 added 3.3%, according "
    "to interest.co.nz’s weekend briefing. The stress moved to credit and to Korea. Barchart flagged hyperscaler "
    "credit risk at a record high and a possible S&P downgrade of Nvidia’s AA rating, and CoreWeave’s credit "
    "troubles drew attention to circular AI financing. South Korea’s KOSPI is down about 50% from its June peak, "
    "and authorities plan to expand a market rescue fund. In the US, October’s goods deficit swelled to $149.5 "
    "billion, the largest for any October, and the year-to-October deficit of $1.26 trillion is barely changed from "
    "a year earlier despite tariffs. The US 10-year yield ended at 4.94%, up 3 basis points on the week; gold rose "
    "to about US$3,635 an ounce, while US oil eased to just under US$83 a barrel. Reuters reported that Taiwan’s "
    "economy is expected to grow at its fastest rate in nearly 50 years on AI demand."
)
PETTIS_SUM = (
    "Three threads this week fit Pettis’s identity that one economy’s surplus is another’s deficit. Europe: citing "
    "an FT report that half of Europe’s industrial companies are under significant financial stress from labour "
    "and energy costs and Chinese competition, he set out the EU’s three options: do nothing and deindustrialise; "
    "force down wages or the social safety net, which would hurt global demand; or intervene in its external "
    "accounts to neutralise foreign unit-labour-cost advantages, “regaining economic sovereignty.” The US: "
    "October’s goods deficit widened for a fourth month as capital-goods imports hit a record, and he said those "
    "imports come mostly from countries that “repress wage growth and domestic demand,” the system Keynes warned "
    "against. China: receivables owed by carmakers approached 3 trillion yuan by September, which he put at about "
    "2% of GDP and outside the official debt figures, and with output still rising in an oversupplied market, even "
    "at a loss, a rising share of it lands on the rest of the world. He also wrote that what mainly drives Chinese "
    "stocks is not growth, profits or even interest rates, as Shanghai rallied on official support pledges, and that "
    "Venezuela’s newly disclosed $237 billion of debt is almost twice its expected GDP. His latest Substack essay is "
    "still “Rebalancing and Technological Breakthroughs” (7 November), which asks whether Beijing is delaying "
    "rebalancing in the hope of a productivity miracle. On this page’s reading, not his, surplus economies’ excess "
    "output keeps flowing to deficit absorbers such as the US and, on a small scale, New Zealand, whose goods "
    "deficit widened in October."
)
PETTIS_PUSHBACK = (
    "Pettis’s third option for Europe is managed trade: intervening in the external accounts to offset other "
    "countries’ wage and subsidy policies. A market-oriented reader can accept his diagnosis that China’s surplus is "
    "policy-made and exports weak demand, yet still want Europe to tackle its own state-made costs first: energy "
    "policy that keeps power expensive, heavy taxes on labour, and regulation that slows investment. Border measures "
    "tend to protect incumbents, raise costs for consumers and invite retaliation, and this week’s US data, a "
    "near-record October deficit after almost two years of higher tariffs, suggests tariffs alone don’t close an "
    "imbalance driven by saving and investment. The freer route is to press surplus countries in trade talks to "
    "free their currencies, interest rates and household incomes, while cutting home-grown distortions."
)
AI = [
    ("2126413886576590925", "Musk’s advice for Grok Bots: give bots specialised roles, like a human company, with a manager bot coordinating them, because an overloaded bot “will start dropping some of the balls.” The most-liked AI post of the week."),
    ("2126397498071670827", "Musk: Grok Bot aims to use whichever model does the best job for each task; Neon is “particularly promising,” and Opus “excellent in most cases.”"),
    ("2125627317263466739", "Anthropic migrated its Messages API from Python to Rust, using teams of Claude agents to track down and fix differences between the old and new services."),
    ("2125616057788637364", "Two weeks after releasing Claude Fable 5.2, Claude’s account showcased what people have explored with it, starting with where the letter A came from."),
    ("2125640447305420950", "Google’s Logan Kilpatrick: Gemini 4 Neon usage is climbing steeply."),
    ("2125638790593274259", "Sam Altman: OpenAI is testing Private Inference, part of OpenAI Private Intelligence, with a small group of customers, because stronger privacy will make frontier AI useful for much more work."),
    ("2125990371897557278", "Altman paid tribute to Ven, one of the earliest believers that OpenAI’s then-current model could solve Millennium Prize problems."),
    ("2126802664591958209", "Demis Hassabis: a ‘hall monitor’-type AI would help keep track of an AI or superintelligence swarm and keep it within bounds."),
]
MAC = [
    ("2126311747627733433", "Peter Schiff: the US goods deficit swelled to $149.5 billion in October, the largest October deficit ever and the third-largest month on record, behind only the pre-tariff rush of early 2025."),
    ("2125837876956897439", "A South Korean financial reporter broke down in tears on air while covering the collapse in stock prices."),
    ("2125877418757926927", "The KOSPI is down about 50% from its June peak, and Korean authorities plan to expand their market rescue fund and stand ready to intervene."),
    ("2125786066766426359", "Barchart: a measure of hyperscalers’ credit risk jumped to a new all-time high."),
    ("2125830357014491258", "Barchart: Nvidia faces a potential downgrade of its AA credit rating by S&P Global."),
    ("2126357480032604482", "CoreWeave’s credit troubles spotlight circular AI financing: Nvidia invested $2 billion in the GPU cloud firm in January and committed to buy capacity it can’t sell to other customers."),
    ("2126458660905730517", "ZeroHedge: the real yield curve hints that a top in the US dollar is near."),
    ("2126453549143888287", "Reuters: Taiwan’s economy is expected to grow at its fastest rate in nearly 50 years on AI demand."),
]
PETTIS = [
    ("2126185898815430988", "Pettis opened a thread on an FT report that half of Europe’s industrial companies are under significant financial stress from high labour and energy costs and Chinese competition."),
    ("2126185924174188780", "Option two, forcing down wage growth or the social safety net to cut unit labour costs, would hurt European households and a global economy that depends on growing demand."),
    ("2126185926552379805", "Option three: intervene in the EU’s external accounts to eliminate foreign unit-labour-cost advantages, “regaining economic sovereignty” from countries that intervene in their own."),
    ("2126564848339484865", "Bloomberg: the US merchandise deficit widened in October for a fourth straight month as capital-goods imports hit a record."),
    ("2126564853808570535", "Pettis: those capital-goods imports come mostly from countries that repress wage growth and domestic demand, the trading system Keynes warned against."),
    ("2126176586592297087", "Receivables in China’s auto manufacturing sector had approached 3 trillion yuan by the end of September, despite Beijing repeatedly ordering carmakers to pay their suppliers."),
    ("2126176601524035706", "As Chinese carmakers keep raising output in a vastly oversupplied market, even selling at a loss, a rising share of that production becomes the rest of the world’s problem."),
    ("2126559145528639803", "On Beijing’s pledge to support capital markets: what mainly drives Chinese stocks, Pettis wrote, is not growth, corporate profits or even interest rates."),
    ("2126560988820381785", "Venezuela disclosed national debt of $237 billion against expected GDP of about $126 billion; Pettis says it can’t work without massive write-offs, especially of external debt."),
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
        "note": "Up from +9,900 in the September 2025 year: a net gain of 60,400 non-New Zealand citizens offset a net loss of 37,800 New Zealand citizens. Latest monthly gain: +3,509 in September (provisional). No new release this week; October figures are due in December.",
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
        "note": "Slightly down from 20,109 in October 2025; September was 20,199. 202,719 work visas were approved in the 12 months to October, up 5.9% on a year earlier. The trend line shows the official monthly series to September.",
        "source": "Immigration NZ data, reported by interest.co.nz",
        "url": "https://www.interest.co.nz/economy/141112/almost-4700-residence-visas-and-20000-work-visas-approved-october-while-overseas",
        "date": "Nov 2026 (official INZ table to Sep 2026)",
        "spark": spark(series_tail(vis, "Approved, month (current FY)", 12)),
    },
]

nz_html = """
<h2>New Zealand</h2>
<div class="nut"><strong>Week in a nutshell.</strong> The kiwi steadied near its 17-year low, ending the week at about US$0.546 with the TWI-5 at 59, as the official count left National, ACT and NZ First one seat short of a majority. Consumer confidence rose above 100 for the first time since January, retail volumes had their biggest quarterly rise since 2021, and Westpac lifted its milk-price forecast to a record $10.25. Westpac trimmed its two-year mortgage rate, but markets price a strong chance of an OCR hike on 9 December.</div>
<div class="prose">
<p>Trade: October’s goods figures came out on 19 November. Exports rose $509 million (7.9%) on a year earlier, to $7.0 billion, but imports rose $1.7 billion (21%), to $9.7 billion, leaving a monthly deficit of $2.8 billion. Two items drove the imports: aircraft and parts were up $711 million because large aircraft were delivered, and petroleum was up $445 million (49%). Leaving the aircraft out would put the deficit at roughly $2.1 billion (our arithmetic). Over the year to October, exports were $86.2 billion and imports $93.7 billion, so the annual goods deficit was $7.5 billion, up from $2.3 billion a year earlier (<a href="https://www.stats.govt.nz/information-releases/overseas-merchandise-trade-october-2026/">Stats NZ, Overseas merchandise trade: October 2026</a>, 19 Nov 2026). The broader figures haven’t changed. The year-ended goods-and-services balance to June 2026 was −$2.95 billion and the current-account deficit 3.2% of GDP, or −$14.58 billion; September-quarter figures are due in December (<a href="https://www.stats.govt.nz/information-releases/balance-of-payments-and-international-investment-position-june-2026-quarter/">Balance of payments, June 2026 quarter</a>, 16 Sep 2026).</p>
<p>The New Zealand dollar ended the week at about US$0.546, down 0.2 cents on the week, with the TWI-5 at 59; on Friday afternoon it was just under 55 US cents and 82.6 Australian cents (<a href="https://www.interest.co.nz/economy/141256/us-trade-deficit-jumps-exposing-flawed-tariff-policies-again-us-inventories-rise">interest.co.nz weekend briefing</a>, 28 Nov 2026; <a href="https://www.interest.co.nz/economy/141252/review-things-you-need-know-you-sign-friday-consumer-mood-improves-bank-leverage">interest.co.nz</a>, 27 Nov 2026). The official election count on 27 November gave National, ACT and NZ First 65 of 130 seats, one short of a majority, so the coalition needs the Opportunity Party’s seven seats (<a href="https://www.reuters.com/3fec1b0a85a0/world/asia-pacific/new-zealands-ruling-coalition-falls-just-short-majority-final-election-count-2026-11-27/">Reuters</a>, 27 Nov 2026). The Reserve Bank’s October monthly averages were a 17-currency TWI of 64.05 and US$0.5632, and its daily series showed 63.14 and US$0.5503 on 18 November (<a href="https://www.rbnz.govt.nz/statistics/series/exchange-and-interest-rates/exchange-rates-and-the-trade-weighted-index">RBNZ B1</a>). For households, a weak kiwi raises the cost of the roughly 24% of consumption that is imported goods, and fuel shows it most clearly. In October petrol prices rose 11.9% in the month and 38.0% on the year, and diesel 71.2% on the year. Electricity was up 9.4%, gas 11.0% and international airfares 13.1% on the year, while food prices fell 0.4% in the month and were 2.3% higher on the year (<a href="https://www.stats.govt.nz/information-releases/selected-price-indexes-october-2026/">Stats NZ, Selected price indexes: October 2026</a>, 17 Nov 2026). Near-term expectations are rising: in the Reserve Bank’s survey of business people and forecasters, one-year-ahead inflation expectations rose to 2.92% from 2.60%, but the two-year measure barely moved, to 2.36% (<a href="https://www.rbnz.govt.nz/statistics/series/economic-indicators/survey-of-expectations">RBNZ Survey of Expectations</a>, 17 Nov 2026; <a href="https://www.westpaciq.com.au/economics/2026/11/first-impression-rbnz-survey-of-inflation-expectations-december-">Westpac</a>, 17 Nov 2026).</p>
<p>The terms of trade are mixed. At the 17 November Global Dairy Trade auction the overall index was unchanged at an average US$4,182 a tonne. Whole milk powder rose 2.7% and skim milk powder 2.2%, but butter fell 6.5%, anhydrous milk fat 8.2% and cheddar 4.1% (<a href="https://www.globaldairytrade.info/blog/behind-the-market-gdt-trading-event-416">GDT, Trading Event 416</a>, 18 Nov 2026). The next auction is on 1 December. The fat slump is already showing up in the trade data: milk-fat export prices were 15% lower in October than a year earlier. ANZ’s commodity index rose 0.6% in October, or 2.5% in NZ-dollar terms; November’s index is due in early December (<a href="https://www.anz.co.nz/content/dam/anzconz/documents/economics-and-market-research/2026/ANZ-CPI-20261104.pdf">ANZ Commodity Price Index</a>, 4 Nov 2026). Westpac raised its farmgate milk price forecast to $10.25/kgMS, above Fonterra’s $10.10 midpoint and a record if it holds (<a href="https://www.interest.co.nz/economy/141252/review-things-you-need-know-you-sign-friday-consumer-mood-improves-bank-leverage">interest.co.nz</a>, 27 Nov 2026). On the import side, Brent ended the week just under US$94 a barrel and US oil just under US$83 (interest.co.nz, 28 Nov 2026). The latest official goods terms of trade, for the June 2026 quarter, fell 9.0% on the quarter because of the jump in petroleum prices, and September-quarter figures are due in early December (<a href="https://www.stats.govt.nz/information-releases/international-trade-june-2026-quarter/">Stats NZ, International trade: June 2026 quarter</a>, 3 Sep 2026). Producer prices rose 0.8% in the September quarter (outputs) and 0.7% (inputs). Stats NZ also corrected past output prices for meat and dairy manufacturing upward (<a href="https://www.stats.govt.nz/information-releases/business-price-indexes-september-2026-quarter/">Stats NZ, Business price indexes</a>, 18 Nov 2026).</p>
<p>There are no new productivity figures. Real GDP per person was $13,410 in the June 2026 quarter (2009/10 prices), up 0.08% on the quarter and still below the September 2022 peak of $13,718 (<a href="https://www.stats.govt.nz/information-releases/gross-domestic-product-june-2026-quarter/">Stats NZ, GDP: June 2026 quarter</a>, 17 Sep 2026). September-quarter GDP is due in December.</p>
<p>Households: the ANZ-Roy Morgan consumer confidence index rose 4 points to 100.2 in November, its highest since January but still below its historical average of 112 (<a href="https://www.anz.co.nz/content/dam/anzconz/documents/economics-and-market-research/2026/ANZ-ConsumerConfidence-20261127.pdf">ANZ</a>, 27 Nov 2026). Retail sales volumes rose $561 million (2.2%) in the September quarter, the largest increase since the December 2021 quarter, led by motor vehicles, pharmaceutical and other store-based retailing, and fuel (<a href="https://www.stats.govt.nz/news/retail-activity-up-2-2-percent-in-the-september-2026-quarter/">Stats NZ</a>, 23 Nov 2026).</p>
<p>Mortgages: the OCR is 2.75%. It was raised in July and September and held on 28 October, and the next decision, with a Monetary Policy Statement, is on 9 December at 2pm (<a href="https://www.rbnz.govt.nz/news-and-events/events/2026/december/monetary-policy-statement-and-ocr-december-2026">RBNZ</a>). Westpac still expects a hike then; traders priced an 83% chance on 28 November, up from 78% on 23 November (<a href="https://x.com/primeterminalx/status/2126775841661039061">Prime Terminal on X</a>), and NZIER expects two more hikes in 2027 (<a href="https://x.com/NZ_Adviser/status/2126104461017858290">NZ Adviser on X</a>, 27 Nov 2026). Governor Anna Breman warned on 19 November that high fuel costs may be spreading into broader prices (<a href="https://www.businessdesk.co.nz/news/anna-breman-leaves-door-open-to-further-reserve-bank-ocr-hikes/ZMGKMJSQE5H4HIRZR5A56LZCUM/">BusinessDesk</a>, 19 Nov 2026). The Reserve Bank’s Financial Stability Report on 17 November said housing vulnerabilities are “present but contained” and the market has softened, especially in Auckland and Wellington, but warned that “recent cost pressures and increases in interest rates may slow or reverse” the easing in financial stress (<a href="https://www.rbnz.govt.nz/financial-stability/financial-stability-report/financial-stability-reports/2026/nov/financial-stability-report-november-2026/web-version">RBNZ FSR</a>, 17 Nov 2026). For borrowers who are refixing, the main banks’ one-year specials are at 4.99% (<a href="https://www.1news.co.nz/2026/11/12/major-bank-lowers-some-mortgage-rates/">1News</a>, 12 Nov 2026), and on 26 November Westpac trimmed its two-year rate by 4 basis points to 5.35%, in line with its main rivals; Kiwibank is at 5.39% (<a href="https://www.interest.co.nz/economy/141234/review-things-you-need-know-you-sign-thursday-westpac-trims-rate-fhb-borrowing">interest.co.nz</a>, 26 Nov 2026). The average major-bank two-year rate fell to 5.35% in October from 5.42%, which cut about $8 a week from payments on a lower-quartile home bought with a 20% deposit (<a href="https://www.interest.co.nz/property/141128/little-movement-overall-mortgage-affordability-first-home-buyers-banks-step-low">interest.co.nz</a>, 19 Nov 2026). Carded standard rates at the end of October were 6.43% floating and 5.54% for a one-year fix (<a href="https://www.rbnz.govt.nz/statistics/series/exchange-and-interest-rates/new-residential-mortgage-standard-interest-rates">RBNZ B20</a>, 6 Nov 2026), and the NZ 10-year government bond yield ended this week at 4.74%, down 8 basis points (<a href="https://www.interest.co.nz/economy/141256/us-trade-deficit-jumps-exposing-flawed-tariff-policies-again-us-inventories-rise">interest.co.nz</a>, 28 Nov 2026). House prices are still slipping. The REINZ index was down 2.1% on the year in October (up 0.1% in the month), the median price was $763,000 (−3.4%) and sales were 23.5% lower (<a href="https://www.reinz.co.nz/Web/Web/News/News-Articles/Market-updates/Regional_price_strength_stands_out_as_October_sales_pace_slows.aspx">REINZ</a>, 13 Nov 2026). Housing lending was $404.76 billion in September, up 5.4% on the year; October’s figure is due shortly (<a href="https://www.rbnz.govt.nz/statistics/series/lending-and-monetary/registered-banks-and-non-bank-lending-institutions-sector-lending">RBNZ C5</a>, 30 Oct 2026).</p>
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
    "The new figures this week are on the labour side. Immigration NZ approved 19,845 work visas in October and "
    "202,719 over the year, up 5.9%, while unemployment is at an 11-year high of 5.7% (174,000 people) and real "
    "hourly earnings are falling (2.89% against CPI of 3.71%). Employers’ access to migrant labour is not slowing "
    "as joblessness rises, which supports the labour half of the thesis. Net migration (+22,600 in the year to "
    "September) stands until the October release in December. The housing and currency links still aren’t "
    "visible: there was no new housing-credit data, house prices were falling in the latest REINZ figures, and the "
    "kiwi’s weakness reflects the strong US dollar and the global risk mood rather than migration flows. Retail "
    "volumes rose 2.2% in the September quarter, the biggest gain since 2021, which shows demand recovering but "
    "doesn’t test the thesis directly. Overall the week doesn’t change the thesis, and the steady flow of work "
    "visas modestly reinforces its labour-market half."
)

tracker_html = f"""
<h2>NZ labour &amp; migration tracker</h2>
<div class="nut"><strong>Thesis check: doesn’t change it (labour half reinforced by steady work-visa approvals; housing and currency links still not visible).</strong> {html.escape(thesis)}</div>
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
<h2>Pettis lens</h2>
<div class="nut"><strong>Week in a nutshell.</strong> {html.escape(PETTIS_SUM)}</div>
<div class="push"><strong>A market-oriented counterpoint.</strong> {html.escape(PETTIS_PUSHBACK)}</div>
{''.join(card(*i) for i in PETTIS)}
{nz_html}
{tracker_html}
<footer>Data from public X posts via Grok Bot and from Stats NZ, the Reserve Bank of New Zealand, Immigration NZ and ANZ as linked. Engagement figures are a snapshot taken when the page was built. © 2026 Simon Manning</footer>
</main></body></html>"""

(D / "index.html").write_text(out)
print("ok", len(AI) + len(MAC) + len(PETTIS), "posts;", now.isoformat())
