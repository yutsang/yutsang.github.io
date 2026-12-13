---
layout: insight
title: "Fail-Closed Equity Research: Teaching Claude Code Not to Do the Math"
date: 2026-08-26
updated: 2026-12-13
tags: [AI, Agents, Engineering]
permalink: /insights/fail-closed-equity-research/
thumbnail: https://images.unsplash.com/photo-1611974789855-9c2a0a7236a3?w=1600&q=90&auto=format&fit=crop
hero_image: https://images.unsplash.com/photo-1611974789855-9c2a0a7236a3?w=2000&q=90&auto=format&fit=crop
excerpt: "An equity research pipeline where deterministic Python does every calculation, the LLM only writes prose around numbers it didn't compute, and the run refuses to publish when the data looks wrong. Packaged as a Claude Code skill and tried on SK hynix."
---

## The problem with "AI does equity research" demos

Paste a filing into a chat window, ask for a DCF, and most tools hand back a
confident number. There's no way to check it. You can't tell whether the
model multiplied the right cells, quietly smoothed over an accounting
anomaly, or picked a plausible-sounding price target out of thin air.

I wanted to try building the opposite: a pipeline where the LLM literally
cannot state a number it didn't get from deterministic code, and where the
system would rather ship nothing than ship something wrong. I built it as a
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
deltas are pure Python functions; none of them call a model. The LLM sits
upstream of that math, researching filings and deciding on a reasonable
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

Every financial figure enters through `sources.py` carrying a source ID, a
retrieval timestamp, and a document status: `preliminary`,
`preliminary_unaudited`, `filed_preliminary`, whatever the filing itself
actually says. Anything without a source doesn't reach the model.

```json
{
  "period": "2Q2026",
  "revenue": 79.3187,
  "operating_profit": 60.5426,
  "net_income": 93.9226,
  "source_id": "skh_ir_q2_26",
  "cross_check_source_id": "sec_6k_q2_26",
  "evidence": "2Q26 release table; SEC 6-K investment-asset note and cross-check"
}
```

## A real anomaly, caught closed

<figure class="post-figure"><img src="/images/posts/sk-hynix-report.png" alt="Top of the SK hynix worked example report: a yellow review-required banner, the report title, and the start of the quality self-review section." loading="lazy"><figcaption>The top of the worked example report. The review-required badge is part of the output, not a footnote added afterwards.</figcaption></figure>

SK hynix's 2Q26 release makes a good stress test. Net income (₩93.92T) came
in higher than revenue (₩79.32T), driven by a large one-time
investment-asset gain. Taken at face value, recurring earnings power looks
badly overstated. `validate_normalized` catches it without knowing anything
about SK hynix specifically:

```python
if net_margin > 1:
    warnings.append({
        "code": "NET_INCOME_GT_REVENUE",
        "period": name,
        "message": "Net income exceeds revenue; isolate non-operating and fair-value items.",
    })
```

In the source pack, net income divided by revenue is 1.18 (93.9226 over 79.3187, both from `skh_ir_q2_26`, cross-checked against the 6-K), so the gate fires. Nothing was wrong with the extraction: the figures match the filing. The gate exists because a correct number can still be the wrong input to a valuation.

This quarter's run came back `status: review_required`,
`publication_allowed: false`, and five warnings in total, two of them
flagging that FY2025 and 1Q2026 data are still preliminary. The report still
gets written. Every warning is printed into it verbatim, and nothing
downstream is allowed to treat a flagged figure as clean.

## Point-in-time

Each research date writes into its own folder,
`data/equities/{ticker}/raw/{date}/`. A new filing creates a new dated
snapshot instead of editing the old one. If a company later restates a
number, you can still compare what the model said before the restatement
against what it says after. A `manifest.json` per run hashes every input
and output file, so a report can be checked against the exact bytes that
produced it, months later.

## What the DCF actually returns

Feed the base-case inputs in: free cash flow tapering from ₩105T to ₩85T
across 2027 to 2031, 9% WACC, 3% terminal growth. The function discounts each
year, computes a terminal value, and returns ₩1,940,801 per share. Swap in
the bear or bull inputs and the same function returns ₩847,792 or
₩4,765,361. The spread is wide on purpose: at this point in the cycle, peak
margin and HBM share carry almost all the weight, and the arithmetic
underneath them barely matters.

| Scenario | WACC | Terminal growth | Value / share |
|---|---:|---:|---:|
| Bear | 10.5% | 2% | ₩847,792 |
| Base | 9.0% | 3% | ₩1,940,801 |
| Bull | 8.0% | 4% | ₩4,765,361 |

The bear and bull rows change the cash-flow forecast as well, which is why
they land outside the grid below.

The full sensitivity grid, holding the cash-flow forecast fixed and varying
only WACC and terminal growth:

| WACC \ g | 2% | 3% | 4% |
|---|---:|---:|---:|
| 8% | ₩2,003,039 | ₩2,295,249 | ₩2,733,563 |
| 9% | ₩1,739,634 | ₩1,940,801 | ₩2,222,434 |
| 10% | ₩1,541,843 | ₩1,687,306 | ₩1,881,257 |

I didn't take the code on trust. I rebuilt the same DCF as live formulas in a
separate spreadsheet tool, ran a formula-evaluation library against it
independent of the Python, and checked all nine cells above against the
pipeline's own output. They matched to the rounding digit.

The full report this run produced is live, with the DCF explorer,
six-quarter forecast tabs, event replay and complete source list: [the rendered SK hynix
report](/downloads/equity-research-skill/sk-hynix-report.html).

## Packaging it as a skill

The pipeline was never the hard part. Deterministic finance maths is a
solved problem. The work sits in the layer around it: given a
company name, find the filings, decide what to trust, write the assumptions
somewhere a person can see them before they become model input, then hand
off to the code. The skill encodes that as a sequence.

1. Research first: official IR releases, the matching regulatory
   filing, a share-count disclosure, a market-price snapshot. All free and
   public. The skill's instructions rule out assuming access to Bloomberg,
   FactSet, or any paid feed.
2. Write the source pack. Every fact gets a citation, a timestamp, a status
   tag.
3. Write the assumptions, then stop and show them to the user before
   running anything. It's the one deliberate pause in an otherwise
   automatic flow, so a plausible catalyst that turned up during research
   can't reshape the base case unseen.
4. Draft the narrative next: thesis, drivers, catalysts, risks, all
   grounded in what step 1 actually turned up.
5. Run the deterministic pipeline. This is the only step that produces a number.
6. Report validation as it came out. A `review_required` run is reported as
   `review_required`.
7. Self-score against a fixed 100-point rubric, and write down what a paid
   data source or another quarter of history would actually add.

The instructions above, as an actual `SKILL.md` you can drop into
`.claude/skills/equity-research/`: [github.com/yutsang/public-skills](https://github.com/yutsang/public-skills).
It's the methodology without the calculation engine, so step 5 still needs
wiring to a deterministic pipeline of your own, shaped like the one
described above.

## What free data can't do

Broker consensus, licensed shipment data, contract pricing. None of it
shows up for free, and no amount of clever prompting produces it. Paying for
it is a decision someone has to make on purpose, and the skill says so
instead of padding the report to look complete. The SK hynix run
scored itself 76 out of 100 and put the gap down to four missing inputs:
reviewed first-half cash flow, point-in-time broker consensus, licensed HBM
shipment and contract-price data, and enough historical vintages to test
the forecasts against. A polished-looking report
doesn't prove forecasting skill. Beating a seasonal-naive baseline over
enough quarters would, and that comparison doesn't exist yet with only one
vintage on file.

## Disclosure

Every number above comes from SK hynix's own public releases and its SEC
6-K filing, retrieved and cited the way the pipeline requires. This
describes a research methodology. It isn't a recommendation to buy, hold,
or sell anything, and neither is the pipeline's own report. Both carry the
same line: educational, not investment advice.

