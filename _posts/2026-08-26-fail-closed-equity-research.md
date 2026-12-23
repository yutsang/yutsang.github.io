---
layout: insight
title: "Fail-Closed Equity Research: Teaching Claude Code Not to Do the Maths"
date: 2026-08-26
updated: 2026-12-23
tags: [AI, Agents, Engineering]
permalink: /insights/fail-closed-equity-research/
hero_image: https://ytsang.com/images/og/fail-closed-equity-research.png
excerpt: "An equity research pipeline where deterministic Python does every calculation, the report's tables are rendered straight from the code's output, and any run with a validation warning is labelled review_required with every warning printed, so nothing is published unflagged. Packaged as a Claude Code skill and tried on SK hynix."
---

## The problem with "AI does equity research" demos

Paste a filing into a chat window, ask for a DCF, and most tools hand back a
confident number. There's no way to check it. You can't tell whether the
model multiplied the right cells, quietly smoothed over an accounting
anomaly, or picked a plausible-sounding price target out of thin air.

I wanted to try building the opposite: a pipeline where every figure in the
report's tables comes from deterministic code, and where a run with any
warning is labelled `review_required` and prints each warning, so a flagged
report is never passed off as clean. I built it as a
local tool, tried it on one real company, SK hynix (KRX 000660), and
packaged the workflow as a Claude Code skill so it can point at any ticker.

Every SK hynix figure below comes from public filings and is there to show
how the system behaves. None of it is investment advice.

## The one rule

Everything else follows from a single constraint, lifted almost word for
word into the skill's own instructions:

> If you catch yourself doing arithmetic to produce a figure that ends up in
> the report, stop. That number belongs in an assumptions file as an input,
> not typed into prose.

Forecasting, discounted cash flow, sensitivity tables, and event-to-valuation
deltas are pure Python functions; none of them call a model. Two things enforce
the rule. The report page is rendered from the code's `results.json`, so the
model cannot edit a table or a headline figure. The numbers typed into the
article's prose are not enforced by code, so the December rerun compared them
with `results.json` by script and they matched. The LLM sits
upstream of that maths, researching filings and deciding on a reasonable
WACC, and downstream of it, turning already-computed numbers into prose.
It does nothing in between.

## Five modules, one direction

```text
sources.py     normalize reported facts, build a source ledger
model.py       six-quarter forecast, short- and long-term DCF
events.py      replay named catalysts through the valuation model
validation.py  fail-closed gates on the normalized data
report.py      assemble a Markdown report from computed numbers + narrative
```

<figure class="post-figure" style="max-width:480px"><img decoding="async" width="480" height="520" src="/images/posts/failclosed-architecture.svg" alt="Architecture in order from top to bottom. A language model works upstream, researching the filings and picking a reasonable WACC. Then five Python modules run in one direction: sources.py, model.py with events.py, validation.py with fail-closed gates, and report.py. A language model works downstream, turning the computed numbers into prose. Any warning makes the run review_required." loading="lazy"><figcaption>Module order as listed in this post. The model does nothing between the research and the prose, the report tables come from results.json, and the report prints every warning.</figcaption></figure>

Every financial figure enters through `sources.py` carrying a source ID, a
retrieval timestamp, and a document status: `preliminary`,
`preliminary_unaudited`, `filed_preliminary`, whatever the filing itself
actually says. Anything without a source doesn't reach the model.

```json
{
  "period": "2Q2026",
  "revenue": 79.318746,
  "operating_profit": 60.542608,
  "net_income": 93.922593,
  "document_status": "half_year_report_not_annual_audited",
  "source_id": "dart_1h26",
  "evidence": "1H26 half-year report, consolidated statement of comprehensive income, 3-month column (2-2)"
}
```

## August run, December rerun

The first run was in August, on preliminary 2Q26 figures. In December the pipeline was rerun on the 3Q26 quarterly filing, filed on 16 November 2026, and a share price of ₩1,191,000 from 14 December. The rerun used a single-file rewrite of the same steps, `engine.py`, instead of the five modules above, and it reproduces the August base DCF of ₩1,940,801 to the won from the August inputs. The skill's pause to show the assumptions was skipped for this rerun: the assumptions are the August ones re-anchored on the new quarter, and they are listed in the report and in `assumptions.json`. The August report stays online as an archive, and every number below is from the December run unless it says August.

## A real anomaly, caught closed

<figure class="post-figure"><img decoding="async" width="1100" height="730" src="/images/posts/sk-hynix-report-dec.png" alt="Top of the December SK hynix worked example report: a yellow review-required banner, the report title, the probability-weighted value per share and the quality self-review score." loading="lazy"><figcaption>The top of the December worked example report. The review-required badge is part of the output, not a footnote added afterwards.</figcaption></figure>

SK hynix's 2Q26 results make a good stress test. Net income (₩93.92T) came
in higher than revenue (₩79.32T), with finance income of ₩65.86T in the quarter.
The half-year filing's note 24 breaks that down, and this run did not read it.
Taken at face value, recurring earnings power looks badly overstated. `validate_normalized` catches it without knowing anything
about SK hynix specifically:

```python
if net_margin > 1:
    warnings.append({
        "code": "NET_INCOME_GT_REVENUE",
        "period": name,
        "message": "Net income exceeds revenue; isolate non-operating and fair-value items.",
    })
```

In the source pack, net income divided by revenue is 1.18 (93.922593 over 79.318746, both from the half-year report filed on DART as `dart_1h26`), so the gate fires. Nothing was wrong with the extraction: the figures match the filing. The gate exists because a correct number can still be the wrong input to a valuation.

The December run came back `status: review_required` with four warnings, and the report prints the same four:

- `NOT_ANNUAL_AUDITED`: 3Q2025, 2Q2026 and 3Q2026 come from statutory quarterly or half-year filings, not annual audited accounts.
- `NET_INCOME_GT_REVENUE`: 2Q2026 net income is above revenue, a ratio of 1.18.
- `DISCOVERY_TIER_PRICE`: the share price comes from Yahoo Finance, a discovery-tier source.
- `POST_PERIOD_ADJUSTMENTS`: net cash and share count are 30 September figures adjusted for the declared dividend and the October part of a buyback.

Two checks came back clear: `PRELIMINARY_DATA`, because no period comes from a preliminary document, and `QOQ_GT_100_PERCENT`, because 3Q26 against 2Q26 was +31.9% on revenue, +37.6% on operating profit and −57.7% on net income. The August article said five warnings. The August report listed four, and the original run log is not in the repository, so the difference was never reconciled. This time the article and the report take the list from the same `results.json`.

The report still gets written. Every warning is printed into it verbatim, and nothing downstream is allowed to treat a flagged figure as clean.

## Point-in-time

Each research date writes into its own folder,
`data/equities/{ticker}/raw/{date}/`. A new filing creates a new dated
snapshot instead of editing the old one. If a company later restates a
number, you can still compare what the model said before the restatement
against what it says after. A `manifest.json` per run hashes every input
and output file, so a report can be checked against the exact bytes that
produced it, months later.

## What the DCF actually returns

Feed the base-case inputs in: free cash flow of ₩119.6T in 2027 (the sum of four forecast quarters) tapering to ₩96.8T by 2031, 9% WACC, 3% terminal growth, net cash of ₩73.39T and 705,173,324 shares. The function discounts each year, computes a terminal value, and returns ₩2,225,737 per share, 86.9% above the ₩1,191,000 close. Swap in the bear or bull inputs and the same function returns ₩766,429 or ₩3,918,078. The bear case uses a 10.5% WACC and 2% terminal growth, and the bull case 8% and 4%. They change the cash-flow forecast as well, which is why they land outside the grid below.

A gap that size is a reason to doubt the inputs, not a finding. The forecast is the August model re-anchored on the 3Q26 actuals, and it has the operating margin fading from 79.7% to 58.7% by 4Q27. If the market expects a steeper fade, the bear case is the closer one.

The full sensitivity grid, holding the cash-flow forecast fixed and varying only WACC and terminal growth:

<table>
<caption>Base-case value per share in ₩ for WACC of 8 to 10% and terminal growth of 2 to 4%, with the cash-flow forecast held fixed</caption>
<thead><tr>
<th scope="col">WACC \ g</th>
<th scope="col" class="num">2%</th>
<th scope="col" class="num">3%</th>
<th scope="col" class="num">4%</th>
</tr></thead>
<tbody>
<tr>
<th scope="row">8%</th>
<td class="num">₩2,297,369</td>
<td class="num">₩2,633,683</td>
<td class="num">₩3,138,153</td>
</tr>
<tr>
<th scope="row">9%</th>
<td class="num">₩1,994,208</td>
<td class="num">₩2,225,737</td>
<td class="num">₩2,549,878</td>
</tr>
<tr>
<th scope="row">10%</th>
<td class="num">₩1,766,564</td>
<td class="num">₩1,933,982</td>
<td class="num">₩2,157,206</td>
</tr>
</tbody></table>

Every input is unrounded, including net cash of 73.393946 trillion rather than 73.4, so there is one set of inputs and one table. The August article printed ₩1 lower than the August report's own script in six cells, because the script used net cash rounded to 69.4. That is not carried forward. I checked the grid against a second implementation: the report page's own JavaScript recomputes all nine cells in the browser from the same inputs, and all nine match to the whole won.

Against August, the base DCF moved from ₩1,940,801 to ₩2,225,737. The rebased cash-flow path accounts for +₩255,820 of that, the net cash change for +₩5,604 and the lower share count for +₩23,512. Part of the first step is a method change: August's 2027 figure (₩105.0T) was not tied to its quarterly table (₩87.1T). 3Q26 itself came in above the August base forecast, with revenue of ₩104.6T against ₩85.0T (+23.1%) and an operating margin of 79.7% against 73.0%. The share price went from ₩1,718,000 to ₩1,191,000 over the same months (−30.7%).

The full report this run produced is live, with the DCF explorer, five-quarter forecast tabs, event replay and complete source list: [the December SK hynix report](/downloads/equity-research-skill/sk-hynix-report-2026-12-14.html). The August report is kept as [an archive](/downloads/equity-research-skill/sk-hynix-report.html). The December run's files are each linked here: the calculation code [engine.py](/downloads/equity-research-skill/sk-hynix-2026-12-14/engine.py), the [assumptions](/downloads/equity-research-skill/sk-hynix-2026-12-14/assumptions.json), the [results](/downloads/equity-research-skill/sk-hynix-2026-12-14/results.json), the [source pack](/downloads/equity-research-skill/sk-hynix-2026-12-14/source_pack.json) and the [manifest with file hashes](/downloads/equity-research-skill/sk-hynix-2026-12-14/manifest.json). The page generator, [render.py](/downloads/equity-research-skill/sk-hynix-2026-12-14/render.py), is there too.

Three different things are easy to mix up here. The five modules above are the August local tool, and they are not published. The single-file `engine.py` is a December rewrite of the same steps, and it is downloadable from the links above. The public skill, [yutsang/public-skills on GitHub](https://github.com/yutsang/public-skills), is the methodology only, with no calculation engine in it.

## Packaging it as a skill

The pipeline was never the hard part. Deterministic finance maths is a
solved problem. The work sits in the layer around it: given a
company name, find the filings, decide what to trust, write the assumptions
somewhere a person can see them before they become model input, then hand
off to the code. The skill encodes that as a sequence.

Research comes first: official IR releases, the matching regulatory filing, a share-count disclosure and a market-price snapshot, all free and public. The skill's instructions rule out assuming access to Bloomberg, FactSet or any paid feed. Next is the source pack, where every fact gets a citation, a timestamp and a status tag.

Then the assumptions are written, and the skill stops to show them to the user before running anything. It is the one deliberate pause in an otherwise automatic flow, so a plausible catalyst that turned up during research cannot reshape the base case unseen. The December rerun skipped that pause, which is why its assumptions are spelled out in the report. After that comes the narrative (thesis, drivers, catalysts, risks), grounded in what the research actually turned up.

The deterministic pipeline runs next, and it is the only step that produces a number. Validation is reported as it came out, so a `review_required` run is reported as `review_required`. The last step is a self-score against a fixed 100-point rubric, with a note on what a paid data source or another quarter of history would add.

The instructions above, as an actual `SKILL.md` you can drop into
`.claude/skills/equity-research/`: [yutsang/public-skills on GitHub](https://github.com/yutsang/public-skills).
It's the methodology without the calculation engine, so the pipeline step still needs
wiring to a deterministic pipeline of your own, shaped like the one
described above.

## What free data can't do

Broker consensus, licensed shipment data, contract pricing. None of it
shows up for free, and no amount of clever prompting produces it. Paying for
it is a decision someone has to make on purpose, and the skill says so
instead of padding the report to look complete. The December SK hynix run
scored itself 75 out of 100 (August: 76) and put the gap down to four missing inputs: point-in-time broker consensus and estimate revisions, HBM shipment volumes and contract prices (licensed data), forecast vintages old enough to test accuracy, and a price source above discovery tier. Reviewed nine-month cash flow, which August listed as missing, is now in the pack. A polished-looking report
doesn't prove forecasting skill. Beating a seasonal-naive baseline over
enough quarters would, and two vintages are not enough: the December forecast starts from the quarter the August one tried to predict. That quarter came in +23.1% above the August revenue forecast and 6.7 points above its margin. It is one data point on forecast error.

## Disclosure

Every company figure above comes from SK hynix's own releases and its DART
quarterly and half-year filings, retrieved and cited the way the pipeline
requires. The share price comes from Yahoo Finance and is the one
discovery-tier input. This
describes a research methodology. It isn't a recommendation to buy, hold,
or sell anything, and neither is the pipeline's own report. Both carry the
same line: educational, not investment advice.

