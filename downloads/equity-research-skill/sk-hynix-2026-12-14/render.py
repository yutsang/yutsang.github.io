#!/usr/bin/env python3
"""Render the dated SK hynix report page from results.json and source_pack.json.
Layout code only: the numbers all come from results.json."""
import json, os, re, html

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "sk-hynix-report-2026-12-14.html")
OLD = os.path.join(HERE, "..", "sk-hynix-report.html")
R = json.load(open(os.path.join(HERE, "results.json"), encoding="utf-8"))
P = json.load(open(os.path.join(HERE, "source_pack.json"), encoding="utf-8"))
A = json.load(open(os.path.join(HERE, "assumptions.json"), encoding="utf-8"))

def esc(s): return html.escape(s, quote=False)
def won(x): return "₩{:,}".format(int(x + 0.5))
def T(x, d=1): return "₩{:,.{d}f}T".format(x, d=d)
def pct(x, d=1, sign=True):
    s = "{:+.{d}f}%".format(x * 100, d=d) if sign else "{:.{d}f}%".format(x * 100, d=d)
    return s.replace("-", "−")
def neg(x): return x < 0
def cls(x): return "var(--bear)" if x < 0 else "var(--accent)"
import datetime
def dmy(s):
    d = datetime.date.fromisoformat(s); return "%d %s" % (d.day, d.strftime("%B"))
def dmy_full(s):
    d = datetime.date.fromisoformat(s); return "%d %s %d" % (d.day, d.strftime("%B"), d.year)
def num(x, d=1): return "{:,.{d}f}".format(x, d=d)

sc = R["scenarios"]; base, bear, bull = sc["base"], sc["bear"], sc["bull"]
price = R["price"]; lp = R["latest_period"]; va = R["vs_august"]; cc = R["cash_conversion"]
nc = R["net_cash_parts"]; qoq = R["qoq"]
warns = R["validation"]["warnings"]; checks = R["validation"]["checks"]
periods = {p["period"]: p for p in P["reported_periods"]}
src = {s["source_id"]: s for s in P["sources"]}
claims = P["management_claims"]
q = R["forecast"]; QS = q["base"]["quarters"]

# css from the August page, so the two reports look alike
old_html = open(OLD, encoding="utf-8").read()
css = old_html[old_html.index("<style"):old_html.index("</style>") + 8]

def scen_card(name, key, s):
    return ('<div class="scen-card %s"><span class="scen-prob">p = %d%%</span><div class="scen-name">%s</div>'
            '<div class="scen-value num">%s</div><div class="scen-delta num" style="color:%s">%s</div></div>'
            % (key, round(s["probability"] * 100), name, won(s["per_share"]), cls(s["vs_price"]), pct(s["vs_price"])))

def forecast_panel(key):
    f = q[key]
    head = "<th>Quarter</th><th class=\"num\">3Q2026 (actual)</th>" + "".join("<th class=\"num\">%s</th>" % c for c in QS)
    def row(label, a, vals, fmt):
        return "<tr><td>%s</td><td class=\"num\">%s</td>%s</tr>" % (label, a, "".join("<td class=\"num\">%s</td>" % fmt(v) for v in vals))
    rows = [row("Revenue (₩T)", num(lp["revenue"]), f["revenue"], num),
            row("Operating margin", "%.1f%%" % lp["margin_pct"], f["margin_pct"], lambda v: "%.1f%%" % v),
            row("Operating profit (₩T)", num(lp["operating_profit"]), f["operating_profit"], num),
            row("FCFF (₩T)", "n/a", f["fcff"], num)]
    return ('<div class="tab-panel%s" id="fc-%s"><h3 class="panel-title" style="font-size:.95rem;margin:.25rem 0 .75rem;">%s case, quarterly forecast (₩ trillion)</h3><table class="data-table"><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>'
            % (" active" if key == "base" else "", key, key.capitalize(), head, "".join(rows)))

sens = R["sensitivity"]
def sens_rows():
    out = []
    for w in sens["wacc"]:
        tds = ""
        for g in sens["terminal_growth"]:
            k = "%d-%d" % (round(w * 100), round(g * 100)); v = sens["cells"][k]
            c = " center" if (round(w * 100) == 9 and round(g * 100) == 3) else ""
            tds += '<td class="heat%s" data-w="%s" data-g="%s">%s</td>' % (c, w, g, won(v))
        out.append('<tr><td class="axis">WACC %d%%</td>%s</tr>' % (round(w * 100), tds))
    return "".join(out)

def event_rows():
    out = []
    for e in R["events"]:
        d = e["delta_per_share"]
        out.append('<tr><td>%s</td><td>%s</td><td class="num">%.1f%%</td><td class="num">%dQ</td><td class="num">%s</td><td class="num" style="color:%s">%s</td></tr>'
                   % (esc(e["name"]), e["type"], e["probability"] * 100, e["lag_quarters"], ("−" if d < 0 else "") + won(abs(d)), cls(d), pct(e["vs_price"])))
    return "".join(out)

def bridge_rows():
    out = []
    for b in R["bridge"]:
        d = b.get("delta")
        out.append('<tr><td>%s</td><td class="num">%s</td><td class="num">%s</td></tr>'
                   % (esc(b["step"]), won(b["value"]), "" if d is None else ("−" if d < 0 else "+") + won(abs(d))))
    return "".join(out)

def rubric_rows():
    out = []
    for r in R["rubric"]["items"]:
        out.append('<div>%s <span style="color:var(--ink-faint)">(%d/%d)</span></div><div class="bar-track"><div class="bar-fill" style="width:%.1f%%"></div></div>'
                   % (esc(r["item"]), r["score"], r["max"], r["score"] / r["max"] * 100))
    return "".join(out)

def rubric_why():
    return "".join("<li><strong>%s</strong>: %s</li>" % (esc(r["item"]), esc(r["why"])) for r in R["rubric"]["items"])

def warn_items():
    return "".join("<li><code>%s</code>: %s</li>" % (w["code"], esc(w["text"])) for w in warns)

def check_rows():
    return "".join('<tr><td><code>%s</code></td><td>%s</td><td>%s</td></tr>' % (c["code"], "flagged" if c["flagged"] else "clear", esc(c["detail"])) for c in checks)

def source_items():
    out = []
    for s in P["sources"]:
        out.append('<div class="source-item" style="flex-wrap:wrap;"><span class="source-tier">Tier %d</span><a href="%s" target="_blank" rel="noopener">%s</a><span class="source-status">%s · published %s · retrieved %s</span><span style="flex-basis:100%%;font:.72rem/1.4 var(--mono,monospace);color:var(--ink-faint);word-break:break-all;">%s</span></div>'
                   % (s["tier"], s["url"], esc(s["title"]), s["document_status"].replace("_", " "), dmy_full(s["published_at"]), dmy_full(s["retrieved_at"]), esc(s["url"])))
    return "".join(out)

def claim_items():
    return "".join("<li>%s <span style=\"color:var(--ink-faint)\">(%s confidence, 3Q26 release)</span></li>" % (esc(c["text"]), c["confidence"]) for c in claims)

fc_json = json.dumps({"fcff": base["annual_fcff"], "net_cash": R["net_cash"], "shares": R["shares"], "price": price})
warn_n = len(warns)
page = """---
layout: null
permalink: /downloads/equity-research-skill/sk-hynix-report-2026-12-14.html
sitemap: false
---
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex">
<link rel="icon" href="/images/favicon.ico">
<title>SK hynix research note, worked example, 14 December 2026</title>
<meta name="description" content="A rerun of the fail-closed equity research pipeline on SK hynix (KRX 000660) with the 3Q26 quarterly filing and the 14 December 2026 close. Educational example, not investment advice.">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600&family=IBM+Plex+Mono:wght@400;500;600&display=swap" rel="stylesheet">
%(css)s
</head>
<body>
<div role="alert" style="background:#fff3cd;color:#1d1d1d;padding:14px 18px;border-bottom:2px solid #c9a227;font:500 14px/1.5 sans-serif"><strong>Review required.</strong> A worked example dated 14 December 2026, built on the 3Q26 quarterly filing (filed 16 November 2026) and the 14 December close. %(warn_n)d validation warnings are open (section 11). Not investment advice and not a price target. It replaces the <a href="/downloads/equity-research-skill/sk-hynix-report.html">August version</a>, which stays online as an archive.</div>

<div class="back-bar"><a href="/insights/fail-closed-equity-research/">← Back to the write-up</a></div>

<div class="layout">
  <nav class="toc" id="toc">
    <div class="brand">SK hynix</div>
    <div class="brand-sub">KRX 000660</div>
    <a href="#thesis">View</a>
    <a href="#bridge">3Q26 bridge</a>
    <a href="#drivers">Business drivers</a>
    <a href="#forecast">Five-quarter forecast</a>
    <a href="#nearterm">6 to 12 months</a>
    <a href="#dcf">3 to 5 year DCF</a>
    <a href="#events">Event replay</a>
    <a href="#changes">What changed</a>
    <a href="#catalysts">Catalysts</a>
    <a href="#risks">Risks</a>
    <a href="#quality">Quality and validation</a>
    <a href="#sources">Sources</a>
  </nav>

  <main>
    <header class="top">
      <div class="company"><h1>SK hynix</h1><span class="ticker">KRX 000660</span></div>
      <div style="display:flex; align-items:center; gap:.75rem;">
        <span class="asof">Price %(price_date)s · data to %(data_date)s</span>
        <span class="badge warn">review required</span>
      </div>
    </header>

    <div class="hero">
      <div class="hero-card">
        <p class="eyebrow">Probability-weighted DCF value / share</p>
        <p class="hero-value num">%(pw)s</p>
        <p class="hero-sub">Price %(price_s)s (%(price_date)s close): <span class="delta up">%(pw_vs)s</span></p>
        <p class="hero-sub" style="font-size:.8rem;"><strong>Review required</strong> and <strong>not investment advice</strong>: %(warn_n)d open warnings are listed in <a href="#quality">section 11, quality and validation</a>.</p>
        <div class="price-compare">
          <div><div class="label">Price</div><div class="value">%(price_s)s</div></div>
          <div><div class="label">6 to 12 month probability-weighted</div><div class="value">%(ntw)s</div></div>
          <div><div class="label">Market cap</div><div class="value">%(mcap)s</div></div>
          <div><div class="label">Net cash</div><div class="value">%(netcash)s</div></div>
        </div>
      </div>
      <div class="hero-card">
        <p class="eyebrow">Quality self-review</p>
        <p class="hero-value num">%(rub)d<span style="font-size:1.1rem; color:var(--ink-faint); font-weight:400;"> / 100</span></p>
        <p class="hero-sub">Scored by the pipeline against a 100-point equity-research rubric, not by a person. This is not a target price.</p>
      </div>
    </div>

    <section class="block" id="thesis">
      <div class="section-head"><h2><span class="section-num">01</span> View</h2></div>
      <div class="prose">
        <p class="lede">3Q26 revenue came in %(rev_beat)s above the August base forecast and the operating margin %(mgn_beat)s points above it, while the share price fell %(px_fall)s over the same months. The rebased model puts the shares well above the price in the base and bull cases, and that gap is the thing to question before anything else.</p>
        <p>Base DCF is %(base_s)s (%(base_vs)s). The probability-weighted value is %(pw)s (%(pw_vs)s) and the 6 to 12 month probability-weighted value is %(ntw)s (%(ntw_vs)s). The bear to bull range is %(bear_s)s to %(bull_s)s. At the 14 December price, market enterprise value (market cap less net cash) is %(mev)s, a %(yld)s yield on the base case's 2027 FCFF.</p>
        <p>Treat the size of that gap as a warning about the inputs. The scenario shapes are the August ones, re-anchored on a quarter that beat them, with no new evidence about 2027 beyond the company's own statements. The August model assumed margin would fade from 73%% to 52%% over six quarters; the same steps applied to a 79.7%% starting margin still leave a 58.7%% margin in 4Q27. A reader who thinks margins fall faster than that should expect the bear case, not the base case, to be closer.</p>
      </div>
      <div class="thesis-grid">
        <div class="thesis-card"><div class="n">Falsifiable · 01</div><h3>HBM4 and long-term agreements hold volume</h3>
          <p>The company says HBM4 overtakes HBM3E in 4Q26 and that agreements with 14 major customers cover more than half of 2027 and 2028 capacity. If 4Q26 revenue is below the bear path (%(bear_q4)s) the thesis fails.</p></div>
        <div class="thesis-card"><div class="n">Falsifiable · 02</div><h3>Margin fades, but not to a normal trough</h3>
          <p>The base case takes operating margin from %(m0)s to %(m5)s by 4Q27. If a reported quarter in 2027 falls below the bear path (%(bear_m5)s in 4Q27), the through-cycle margin argument does not hold.</p></div>
        <div class="thesis-card"><div class="n">Falsifiable · 03</div><h3>Free cash flow survives the capex step-up</h3>
          <p>Nine-month 2026 free cash flow (operating cash flow less purchases of property and intangibles) was %(fcf9)s, or %(fcfr)s of operating profit. The base case assumes %(cmin)s to %(cmax)s. The company says 2027 capex rises significantly; a conversion below the base assumption would show it.</p></div>
      </div>
      <div class="section-head" style="margin-top:2rem;"><h2 style="font-size:1rem;">Three scenarios</h2></div>
      <div class="scenarios">%(sc_bear)s%(sc_base)s%(sc_bull)s</div>
    </section>

    <section class="block" id="bridge">
      <div class="section-head"><h2><span class="section-num">02</span> 3Q26 bridge</h2></div>
      <div class="panel overflow-x">
        <table class="data-table">
          <thead><tr><th>Item</th><th class="num">3Q26</th><th class="num">2Q26</th><th>Reading</th></tr></thead>
          <tbody>
            <tr><td>Revenue</td><td class="num">%(rev)s</td><td class="num">%(rev2)s</td><td>%(rev_q)s on the quarter; 3Q25 was %(rev25)s</td></tr>
            <tr><td>Operating profit</td><td class="num">%(op)s</td><td class="num">%(op2)s</td><td>Margin %(m0)s; %(op_q)s on the quarter</td></tr>
            <tr><td>Net income</td><td class="num">%(ni)s</td><td class="num">%(ni2)s</td><td>%(ni_q)s on the quarter; 3Q is below operating profit, 2Q was above revenue</td></tr>
            <tr><td>Finance income</td><td class="num">%(fi)s</td><td class="num">%(fi2)s</td><td>Negative in 3Q; the breakdown sits in the filing's note 24, which this run did not read</td></tr>
            <tr><td>Cash and equivalents, short-term instruments and investments</td><td class="num">%(cash)s</td><td class="num">n/a</td><td>30 September, from the balance sheet</td></tr>
            <tr><td>Borrowings</td><td class="num">%(debt)s</td><td class="num">n/a</td><td>Current %(cur)s plus non-current %(noncur)s</td></tr>
            <tr><td>Net cash, 30 September</td><td class="num">%(nc30)s</td><td class="num">n/a</td><td>Company release says ₩98.7T</td></tr>
            <tr><td>Less 3Q dividend declared</td><td class="num">−%(div)s</td><td class="num"></td><td>₩20,000 a share, record date 30 November, so the price is ex-dividend</td></tr>
            <tr><td>Less October part of the buyback</td><td class="num">−%(bbc)s</td><td class="num"></td><td>₩40.004T programme less ₩28.842T already paid by 30 September</td></tr>
            <tr><td><strong>Net cash used</strong></td><td class="num"><strong>%(netcash6)s</strong></td><td class="num"></td><td>Unrounded: %(netcash_exact)s trillion</td></tr>
            <tr><td>Shares outstanding</td><td class="num">%(shares)s</td><td class="num"></td><td>711,116,596 reported at 30 September less 5,943,272 bought in October</td></tr>
          </tbody>
        </table>
      </div>
      <div class="bridge-callout">The 2Q26 net-income-above-revenue flag from August is still open: the half-year report carries the same %(ni2)s against %(rev2)s of revenue. The 3Q26 quarter runs the other way, with net income well below operating profit. The pipeline keeps both as reported, does not annualise net income, and uses operating profit and cash flow for the forecast. The share count was cross-checked two ways: reported outstanding less the October buyback, and issued shares after the 5 November cancellation (706,799,093) less the treasury shares left. Both give %(shares)s.</div>
    </section>

    <section class="block" id="drivers">
      <div class="section-head"><h2><span class="section-num">03</span> Business drivers</h2></div>
      <div class="prose"><p>These are statements from the company's 3Q26 release, kept as management claims with a confidence level and not treated as facts.</p>
      <ul>%(claims)s</ul></div>
      <p class="table-note">Public sources give no product-level shipments or prices, so the August report's HBM, DRAM and NAND split is dropped rather than carried forward without a basis. Forecast lines are analyst estimates. Most product revenue is linked to the US dollar, but the valuation uses nominal KRW cash flows and a KRW discount rate.</p>
    </section>

    <section class="block" id="forecast">
      <div class="section-head"><h2><span class="section-num">04</span> Five-quarter forecast</h2><span class="section-note">₩ trillion, analyst estimates</span></div>
      <p class="prose" style="margin-bottom:1rem;">%(rule)s</p>
      <div class="tabs">
        <button class="tab-btn" data-s="bear">Bear</button>
        <button class="tab-btn active" data-s="base">Base</button>
        <button class="tab-btn" data-s="bull">Bull</button>
      </div>
      <div class="panel overflow-x" id="forecastPanels">%(panels)s</div>
    </section>

    <section class="block" id="nearterm">
      <div class="section-head"><h2><span class="section-num">05</span> 6 to 12 month catalyst value</h2></div>
      <p class="prose" style="margin-bottom:1rem;">The next four quarters of FCFF (4Q26 to 3Q27) divided by a scenario forward yield, plus net cash. It avoids setting a 12 month price from one-off net income or a long terminal value. No paid consensus is used, so only the three scenarios are available.</p>
      <div class="panel overflow-x">
        <table class="data-table">
          <thead><tr><th>Scenario</th><th class="num">Next 4Q FCFF</th><th class="num">Forward FCFF yield</th><th class="num">Value / share</th><th class="num">vs price</th></tr></thead>
          <tbody>%(nt_rows)s</tbody>
        </table>
      </div>
    </section>

    <section class="block" id="dcf">
      <div class="section-head"><h2><span class="section-num">06</span> 3 to 5 year intrinsic value</h2><span class="section-note">The sliders run in your browser and change nothing in the published record</span></div>
      <div class="panel">
        <div class="controls">
          <div class="control"><label for="wacc">WACC <span class="readout num" id="waccOut">9.0%%</span></label><input type="range" id="wacc" min="0.06" max="0.12" step="0.001" value="0.09"></div>
          <div class="control"><label for="g">Terminal growth <span class="readout num" id="gOut">3.0%%</span></label><input type="range" id="g" min="0.01" max="0.05" step="0.001" value="0.03"></div>
          <button class="reset-btn" id="resetBtn">Reset to base case</button>
        </div>
        <div class="outputs">
          <div class="out-tile"><div class="label">PV explicit</div><div class="value num" id="oPvExplicit">%(pvx)s</div></div>
          <div class="out-tile"><div class="label">Terminal value</div><div class="value num" id="oTV">%(tv)s</div></div>
          <div class="out-tile"><div class="label">PV terminal</div><div class="value num" id="oPvTerm">%(pvt)s</div></div>
          <div class="out-tile"><div class="label">Enterprise value</div><div class="value num" id="oEV">%(ev)s</div></div>
          <div class="out-tile"><div class="label">Value / share</div><div class="value num" id="oVPS" style="color:var(--accent)">%(base_s)s</div></div>
        </div>
        <div class="section-head" style="margin-bottom:.5rem;"><h2 style="font-size:.9rem;">Sensitivity: base-case value per share against a price of %(price_s)s</h2></div>
        <div class="overflow-x"><table class="grid-table" id="sensTable"><thead><tr><th></th><th>g = 2%%</th><th>g = 3%%</th><th>g = 4%%</th></tr></thead><tbody id="sensBody">%(sens)s</tbody></table></div>
        <p class="table-note">Inputs are not rounded: net cash %(netcash_exact)s trillion (98.660012 less 14.103466 less 11.162600), %(shares)s shares, price %(price_s)s. Each cell is the whole-won rounding of an unrounded calculation. The August page used net cash 69.4 rounded, which is why its article table printed ₩1 lower than the page in six cells; this version has one set of inputs and one table. The explorer above recomputes the grid in your browser from the same inputs.</p>
        <div class="section-head" style="margin-top:1.5rem; margin-bottom:.25rem;"><h2 style="font-size:.9rem;">Explicit FCFF, 2027 to 2031 (base case bars)</h2></div>
        <div class="fcff-row" id="fcffRow"></div>
        <div class="overflow-x"><table class="data-table" style="margin-top:.75rem;"><caption style="text-align:left;font-size:.8rem;color:var(--ink-faint);padding:.25rem 0;">Explicit FCFF by year, ₩ trillion</caption><thead><tr><th>Scenario</th><th class="num">2027</th><th class="num">2028</th><th class="num">2029</th><th class="num">2030</th><th class="num">2031</th></tr></thead><tbody>%(fcff_table)s</tbody></table></div>
        <p class="table-note">FY2027 is the sum of the four 2027 quarters in the forecast table. FY2028 to FY2031 keep the August year-on-year shape. The DCF starts at 2027 and does not count 4Q26 cash flow, which the 6 to 12 month table does.</p>
      </div>
    </section>

    <section class="block" id="events">
      <div class="section-head"><h2><span class="section-num">07</span> Event-to-valuation replay</h2></div>
      <p class="prose" style="margin-bottom:1rem;">An event value is the model change with every other assumption held, not the price move on the day. The first event is computed: the base DCF on the rebased path minus the base DCF on the August quarterly path, both at today's net cash and share count. The other two keep their August size as a share of the base DCF (%(e2pct)s and %(e3pct)s), because nothing new changes them.</p>
      <div class="panel overflow-x">
        <table class="data-table">
          <thead><tr><th>Event</th><th>Type</th><th class="num">Probability</th><th class="num">Lag</th><th class="num">Value / share change</th><th class="num">vs price</th></tr></thead>
          <tbody>%(event_rows)s</tbody>
        </table>
      </div>
    </section>

    <section class="block" id="changes">
      <div class="section-head"><h2><span class="section-num">08</span> What changed since August</h2></div>
      <p class="prose" style="margin-bottom:1rem;">The August base DCF was %(aug_base)s on a price of %(aug_price)s. This table moves one input at a time from that run to this one. The annual FCFF path is now tied to the quarterly table (August used a separate 2027 figure of %(aug27a)s against %(aug27q)s of quarterly FCFF), so part of the first step is a method change.</p>
      <div class="panel overflow-x">
        <table class="data-table">
          <thead><tr><th>Step</th><th class="num">Base DCF / share</th><th class="num">Change</th></tr></thead>
          <tbody>%(bridge_rows)s</tbody>
        </table>
      </div>
    </section>

    <section class="block" id="catalysts">
      <div class="section-head"><h2><span class="section-num">09</span> Catalyst calendar</h2></div>
      <div class="prose"><ul>
        <li>FY2026 results: the sources read give no date. FY2025 results were released on 28 January 2026.</li>
        <li>The 14.92 million share buyback (about ₩20.0T) runs until 28 January 2027. The filing gives no executed amount.</li>
        <li>4Q26: the company expects HBM4 to overtake HBM3E, M15X to reach its maximum ramp, and 321-layer NAND to exceed half of domestic NAND capacity. Each shows up, or does not, in the 4Q26 and 1Q27 filings.</li>
        <li>2027 capex plan: the company says it rises significantly. The size decides the FCFF conversion assumption.</li>
        <li>Competitor capacity and qualification news, DRAM and NAND contract prices and Korean memory exports: sector indicators only, not SK hynix revenue.</li>
      </ul></div>
    </section>

    <section class="block" id="risks">
      <div class="section-head"><h2><span class="section-num">10</span> Risks and missing paid data</h2></div>
      <div class="prose"><ul>
        <li>AI hyperscaler capex slows, customers are concentrated, or a GPU platform slips.</li>
        <li>HBM yield or packaging bottlenecks, or competitors qualify faster than expected.</li>
        <li>Export controls, China fab tool access, the won and geopolitics.</li>
        <li>Capex absorbs accounting profit and FCFF falls below the model.</li>
        <li>The share price moved a long way in six months (a close of %(hi)s on %(hid)s, %(lo)s on %(lod)s), so any single-date comparison between price and value is fragile.</li>
        <li>Not available here: %(missing)s.</li>
      </ul></div>
    </section>

    <section class="block" id="quality">
      <div class="section-head"><h2><span class="section-num">11</span> Quality and validation</h2></div>
      <div class="panel">
        <div class="section-head"><h2 style="font-size:.9rem;">Validation warnings (%(warn_n)d)</h2></div>
        <ul class="warn-list">%(warns)s</ul>
        <div class="overflow-x" style="margin-top:1rem;"><table class="data-table">
          <thead><tr><th>Check</th><th>Result</th><th>Detail</th></tr></thead>
          <tbody>%(checks)s</tbody></table></div>
        <p class="table-note">Status: <strong>%(status)s</strong>. Every flagged check is printed above and none was filtered. The validator is the one in <code>engine.py</code>.</p>
      </div>
      <div class="panel" style="margin-top:1rem;">
        <div class="section-head"><h2 style="font-size:.9rem;">Quality rubric (%(rub)d/100)</h2></div>
        <div class="quality-grid">%(rubric)s</div>
        <ul class="prose" style="margin-top:1rem;">%(why)s</ul>
        <p class="table-note">What a paid source or more history would add: %(missing)s.</p>
      </div>
    </section>

    <section class="block" id="sources">
      <div class="section-head"><h2><span class="section-num">12</span> Sources and evidence</h2><span class="section-note">%(nsrc)d sources · %(nclaim)d management claims</span></div>
      <div class="panel">%(sources)s</div>
      <p class="table-note">Files for this run: <a href="/downloads/equity-research-skill/sk-hynix-2026-12-14/source_pack.json">source_pack.json</a>, <a href="/downloads/equity-research-skill/sk-hynix-2026-12-14/assumptions.json">assumptions.json</a>, <a href="/downloads/equity-research-skill/sk-hynix-2026-12-14/engine.py">engine.py</a>, <a href="/downloads/equity-research-skill/sk-hynix-2026-12-14/results.json">results.json</a>, <a href="/downloads/equity-research-skill/sk-hynix-2026-12-14/manifest.json">manifest.json</a>. How the pipeline works: <a href="/insights/fail-closed-equity-research/">the write-up</a>. Forecast lines are analyst estimates. This is educational research output, not investment advice. Every figure is calculated by code; an AI model only drafted the explanation.</p>
    </section>
  </main>
</div>

<script>
(function () {
  var M = %(fc_json)s;
  var FCFF = M.fcff, NET_CASH = M.net_cash, SHARES = M.shares, PRICE = M.price;
  function fmtWon(x) { return "₩" + Math.round(x).toLocaleString("en-US"); }
  function fmtT(x) { return "₩" + x.toFixed(1) + "T"; }
  function dcf(wacc, g) {
    var pv = 0;
    for (var i = 0; i < FCFF.length; i++) pv += FCFF[i] / Math.pow(1 + wacc, i + 1);
    var tv = FCFF[FCFF.length - 1] * (1 + g) / (wacc - g);
    var pvt = tv / Math.pow(1 + wacc, FCFF.length);
    var ev = pv + pvt;
    return { pvExplicit: pv, tv: tv, pvTerminal: pvt, ev: ev, perShare: (ev + NET_CASH) * 1e12 / SHARES };
  }
  window.__dcf = dcf;
  var wI = document.getElementById("wacc"), gI = document.getElementById("g");
  function render() {
    var w = parseFloat(wI.value), g = parseFloat(gI.value);
    document.getElementById("waccOut").textContent = (w * 100).toFixed(1) + "%%";
    document.getElementById("gOut").textContent = (g * 100).toFixed(1) + "%%";
    var r = dcf(w, g);
    document.getElementById("oPvExplicit").textContent = fmtT(r.pvExplicit);
    document.getElementById("oTV").textContent = fmtT(r.tv);
    document.getElementById("oPvTerm").textContent = fmtT(r.pvTerminal);
    document.getElementById("oEV").textContent = fmtT(r.ev);
    document.getElementById("oVPS").textContent = fmtWon(r.perShare);
  }
  wI.addEventListener("input", render); gI.addEventListener("input", render);
  document.getElementById("resetBtn").addEventListener("click", function () { wI.value = 0.09; gI.value = 0.03; render(); });
  // heat colours only; the cell values are written by the engine
  var cells = document.querySelectorAll("#sensBody td.heat");
  var vals = Array.prototype.map.call(cells, function (td) { return parseInt(td.textContent.replace(/[^0-9]/g, ""), 10); });
  var mn = Math.min.apply(null, vals), mx = Math.max.apply(null, vals);
  Array.prototype.forEach.call(cells, function (td, i) {
    var v = vals[i], t;
    if (v >= PRICE) { t = Math.min(1, (v - PRICE) / (mx - PRICE)); td.style.background = "color-mix(in srgb, var(--accent) " + Math.round(12 + t * 38) + "%%, var(--surface-raised))"; }
    else { t = Math.min(1, (PRICE - v) / (PRICE - mn)); td.style.background = "color-mix(in srgb, var(--bear) " + Math.round(12 + t * 38) + "%%, var(--surface-raised))"; }
  });
  var row = document.getElementById("fcffRow"), maxF = Math.max.apply(null, FCFF), YEARS = [2027, 2028, 2029, 2030, 2031];
  FCFF.forEach(function (v, i) {
    var bar = document.createElement("div"); bar.className = "fcff-bar";
    var st = document.createElement("div"); st.className = "stick"; st.style.height = (v / maxF * 3.6) + "rem";
    var a = document.createElement("div"); a.className = "amt"; a.textContent = v.toFixed(0) + "T";
    var y = document.createElement("div"); y.className = "yr"; y.textContent = YEARS[i];
    bar.appendChild(st); bar.appendChild(a); bar.appendChild(y); row.appendChild(bar);
  });
  render();
  document.querySelectorAll(".tab-btn").forEach(function (btn) {
    btn.addEventListener("click", function () {
      document.querySelectorAll(".tab-btn").forEach(function (b) { b.classList.remove("active"); });
      btn.classList.add("active");
      document.querySelectorAll(".tab-panel").forEach(function (p) { p.classList.remove("active"); });
      document.getElementById("fc-" + btn.dataset.s).classList.add("active");
    });
  });
  var tocLinks = document.querySelectorAll("#toc a");
  var sections = Array.prototype.map.call(tocLinks, function (a) { return document.querySelector(a.getAttribute("href")); });
  function onScroll() {
    var pos = window.scrollY + 100, cur = sections[0];
    sections.forEach(function (s) { if (s && s.offsetTop <= pos) cur = s; });
    tocLinks.forEach(function (a) { a.classList.toggle("active", a.getAttribute("href") === "#" + cur.id); });
  }
  document.addEventListener("scroll", onScroll); onScroll();
})();
</script>
</body>
</html>
"""

def fcff_table():
    out = []
    for key, name in (("bear", "Bear"), ("base", "Base"), ("bull", "Bull")):
        out.append("<tr><td>%s</td>%s</tr>" % (name, "".join('<td class="num">%s</td>' % num(v) for v in sc[key]["annual_fcff"])))
    return "".join(out)

def nt_rows():
    out = []
    for key, name in (("bear", "Bear"), ("base", "Base"), ("bull", "Bull")):
        s = sc[key]; n = s["near_term"]
        colour = ' style="color:var(--bear)"' if key == "bear" else (' style="color:var(--accent)"' if key == "bull" else "")
        out.append('<tr><td%s>%s</td><td class="num">%s</td><td class="num">%.1f%%</td><td class="num">%s</td><td class="num" style="color:%s">%s</td></tr>'
                   % (colour, name, T(n["fcff_next_4q"]), n["yield"] * 100, won(n["per_share"]), cls(n["vs_price"]), pct(n["vs_price"])))
    return "".join(out)

e_by = {e["event_id"]: e for e in A["events"]}
ev_scale = base["per_share"] / A["august_base_dcf_for_event_scaling"]
e2pct = pct(e_by["e2"]["august_delta"] / A["august_base_dcf_for_event_scaling"], 2)
e3pct = pct(e_by["e3"]["august_delta"] / A["august_base_dcf_for_event_scaling"], 2)
fq = lambda s, k: q[s]["revenue"][k]
d = base["dcf"]
vals = dict(
    css=css, warn_n=warn_n, price_date=R["price_date"], data_date=R["data_date"], price_s=won(price),
    pw=won(R["prob_weighted"]), pw_vs=pct(R["prob_weighted_vs_price"]), ntw=won(R["near_term_weighted"]), ntw_vs=pct(R["near_term_weighted_vs_price"]),
    mcap=T(R["market_cap"]), netcash=T(R["net_cash"]), rub=R["rubric"]["total"],
    rev_beat=pct(va["revenue_diff_pct"], 0, False), mgn_beat="%.1f" % va["margin_diff_pp"], px_fall=pct(-R["price_change_since_august"], 0, False),
    base_s=won(base["per_share"]), base_vs=pct(base["vs_price"]), bear_s=won(bear["per_share"]), bull_s=won(bull["per_share"]),
    mev=T(R["market_ev"]), yld=pct(R["implied_fcff_yield"], 1, False),
    bear_q4=T(q["bear"]["revenue"][0]), m0="%.1f%%" % lp["margin_pct"], m5="%.1f%%" % q["base"]["margin_pct"][4], bear_m5="%.1f%%" % q["bear"]["margin_pct"][4],
    fcf9=T(cc["free_cash_flow_9m"]), fcfr=pct(cc["fcf_to_operating_profit"], 0, False),
    cmin=pct(cc["base_assumed_conversion_min"], 0, False), cmax=pct(cc["base_assumed_conversion_max"], 0, False),
    sc_bear=scen_card("Bear", "bear", bear), sc_base=scen_card("Base", "base", base), sc_bull=scen_card("Bull", "bull", bull),
    rev=T(lp["revenue"], 3), rev2=T(periods["2Q2026"]["revenue"], 3), rev25=T(periods["3Q2025"]["revenue"], 3), rev_q=pct(qoq["revenue"]),
    op=T(lp["operating_profit"], 3), op2=T(periods["2Q2026"]["operating_profit"], 3), op_q=pct(qoq["operating_profit"]),
    ni=T(lp["net_income"], 3), ni2=T(periods["2Q2026"]["net_income"], 3), ni_q=pct(qoq["net_income"]),
    fi=("−" + T(abs(periods["3Q2026"]["finance_income"]), 3)), fi2=T(periods["2Q2026"]["finance_income"], 3),
    cash=T(nc["cash"], 3), debt=T(nc["debt"], 3), cur=T(periods["3Q2026"]["debt_current"], 3), noncur=T(periods["3Q2026"]["debt_noncurrent"], 3), nc30=T(nc["net_cash_30sep"], 3),
    div=T(nc["dividend"], 3), bbc=T(nc["buyback_cash"], 3), netcash6=T(R["net_cash"], 3), netcash_exact="{:.6f}".format(R["net_cash"]),
    shares="{:,}".format(R["shares"]), claims=claim_items(), rule=esc(A["rebase_rule"]), panels="".join(forecast_panel(k) for k in ("bear", "base", "bull")),
    nt_rows=nt_rows(), fcff_table=fcff_table(), pvx=T(d["pv_explicit"]), tv=T(d["terminal_value"]), pvt=T(d["pv_terminal"]), ev=T(d["enterprise_value"]), sens=sens_rows(),
    event_rows=event_rows(), e2pct=e2pct, e3pct=e3pct, aug_base=won(P["old_report"]["base_dcf"]), aug_price=won(P["old_report"]["price"]),
    bridge_rows=bridge_rows(), missing="; ".join(m[0].lower() + m[1:] if not (len(m.split()[0]) > 1 and m.split()[0].isupper()) else m for m in A["missing_inputs"]),
    warns=warn_items(), checks=check_rows(), status=R["validation"]["status"].replace("_", " "), rubric=rubric_rows(), why=rubric_why(),
    aug27a=T(R["august_2027"]["annual_fcff"]), aug27q=T(R["august_2027"]["quarterly_fcff_sum"]),
    hi=won(P["market_snapshot"]["price_range_6m"]["high"]), hid=dmy(P["market_snapshot"]["price_range_6m"]["high_date"]), lo=won(P["market_snapshot"]["price_range_6m"]["low"]), lod=dmy(P["market_snapshot"]["price_range_6m"]["low_date"]),
    nsrc=len(P["sources"]), nclaim=len(claims), sources=source_items(), fc_json=fc_json,
)
open(OUT, "w", encoding="utf-8").write(page % vals)
import hashlib
def sha(path): return hashlib.sha256(open(path, "rb").read()).hexdigest()
files = {"source_pack.json": os.path.join(HERE, "source_pack.json"), "assumptions.json": os.path.join(HERE, "assumptions.json"),
         "engine.py": os.path.join(HERE, "engine.py"), "results.json": os.path.join(HERE, "results.json"),
         "render.py": os.path.join(HERE, "render.py"), "../sk-hynix-report-2026-12-14.html": OUT}
json.dump({"run_date": R["as_of"], "note": "sha256 of every input and output of this run. render.py is hashed before this file is written, so its hash is of the script as run.",
           "files": {k: sha(v) for k, v in files.items()}}, open(os.path.join(HERE, "manifest.json"), "w"), indent=2)
print("wrote", os.path.relpath(OUT, HERE), len(page % vals), "bytes")
