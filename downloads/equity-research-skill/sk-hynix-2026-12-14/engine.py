#!/usr/bin/env python3
"""Deterministic valuation engine for the SK hynix worked example.

Reads source_pack.json and assumptions.json, validates the pack, rebuilds the
forecast, runs the DCF, sensitivity, near-term and event calculations, and writes
results.json. It makes no model calls. Every number printed in the report and the
article comes from results.json.

Usage: python3 engine.py
"""
import json, math, os

HERE = os.path.dirname(os.path.abspath(__file__))


def load(name):
    with open(os.path.join(HERE, name), encoding="utf-8") as f:
        return json.load(f)


def dcf(fcff, wacc, g, net_cash, shares):
    """Same formula as the August report page script. FCFF in KRW trillion."""
    if wacc <= g:
        raise ValueError("wacc must exceed terminal growth")
    pv_explicit = sum(c / (1 + wacc) ** (i + 1) for i, c in enumerate(fcff))
    tv = fcff[-1] * (1 + g) / (wacc - g)
    pv_terminal = tv / (1 + wacc) ** len(fcff)
    ev = pv_explicit + pv_terminal
    equity = ev + net_cash
    per_share = equity * 1e12 / shares
    return {"pv_explicit": pv_explicit, "terminal_value": tv, "pv_terminal": pv_terminal,
            "enterprise_value": ev, "equity_value": equity, "per_share": per_share}


def won(x):
    """Whole-won rounding, half up, the way the page script rounds."""
    frac = x - math.floor(x)
    assert abs(frac - 0.5) > 1e-6, "value too close to a rounding boundary: %r" % x
    return int(math.floor(x + 0.5))


def annual_path(q27_sum, august_annual):
    base = august_annual["values"][0]
    return [q27_sum * v / base for v in august_annual["values"]]


def main():
    pack, A = load("source_pack.json"), load("assumptions.json")
    periods = pack["reported_periods"]
    snap = pack["market_snapshot"]
    old = pack["old_report"]
    latest = periods[-1]
    assert latest["period"] == A["anchor_period"]

    # ---- balance sheet and share count, with post-period items ----
    items = {i["item_id"]: i for i in pack["post_period_items"]}
    div = items["dividend_3q26"]["cash_trillion"]
    bb = items["buyback_oct"]
    bb_cash = bb["cost_total_trillion"] - bb["cash_paid_to_sep30_trillion"]
    bb_shares = bb["shares_total_acquired"] - bb["shares_acquired_to_sep30"]
    net_cash_30sep = latest["cash"] - latest["debt"]
    net_cash = net_cash_30sep - div - bb_cash
    shares = snap["shares_outstanding_reported"] - bb_shares
    # cross-check: issued shares after cancellation minus treasury shares left after the cancellation
    treasury_after = snap["treasury_shares_30sep"] + bb_shares - bb["shares_total_acquired"]
    shares_check = snap["issued_shares_after_cancellation"] - treasury_after
    assert shares_check == shares, (shares_check, shares)
    price = snap["close"]
    market_cap = price * shares / 1e12

    # ---- forecast rebuild ----
    ab = A["august_forecast"]
    base_old = ab["base"]
    actual_rev = latest["revenue"]
    actual_margin = latest["operating_profit"] / latest["revenue"] * 100
    n = len(A["forecast_quarters"])  # 5
    def conv(s, k):
        o = ab[s]
        return o["fcff"][k] / (o["revenue"][k] * o["margin_pct"][k] / 100)
    base_rev = [actual_rev]
    for k in range(1, n + 1):
        base_rev.append(base_rev[-1] * base_old["revenue"][k] / base_old["revenue"][k - 1])
    base_mgn = [actual_margin + (base_old["margin_pct"][k] - base_old["margin_pct"][0]) for k in range(n + 1)]
    fc = {}
    for s in ("bear", "base", "bull"):
        rev, mgn, op, fcff, cv = [], [], [], [], []
        for k in range(1, n + 1):
            r = base_rev[k] * (ab[s]["revenue"][k] / base_old["revenue"][k])
            m = base_mgn[k] + (ab[s]["margin_pct"][k] - base_old["margin_pct"][k])
            c = conv(s, k)
            rev.append(r); mgn.append(m); op.append(r * m / 100); cv.append(c); fcff.append(r * m / 100 * c)
        fc[s] = {"quarters": A["forecast_quarters"], "revenue": rev, "margin_pct": mgn, "operating_profit": op,
                 "fcff_conversion": cv, "fcff": fcff}

    # ---- annual FCFF, DCF per scenario ----
    sc = A["scenarios"]
    out_s = {}
    for s in ("bear", "base", "bull"):
        q27 = sum(fc[s]["fcff"][1:5])  # 1Q27..4Q27
        path = annual_path(q27, A["august_annual_fcff"])
        d = dcf(path, sc[s]["wacc"], sc[s]["terminal_growth"], net_cash, shares)
        nt = sum(fc[s]["fcff"][0:4])  # 4Q26..3Q27
        nt_val = (nt / sc[s]["forward_fcff_yield"] + net_cash) * 1e12 / shares
        out_s[s] = {"probability": sc[s]["probability"], "wacc": sc[s]["wacc"], "terminal_growth": sc[s]["terminal_growth"],
                    "annual_fcff": path, "dcf": d, "per_share": d["per_share"], "vs_price": d["per_share"] / price - 1,
                    "near_term": {"fcff_next_4q": nt, "yield": sc[s]["forward_fcff_yield"], "per_share": nt_val, "vs_price": nt_val / price - 1}}
    prob_weighted = sum(out_s[s]["probability"] * out_s[s]["per_share"] for s in out_s)
    nt_weighted = sum(out_s[s]["probability"] * out_s[s]["near_term"]["per_share"] for s in out_s)

    # ---- sensitivity (base FCFF path) ----
    base_path = out_s["base"]["annual_fcff"]
    grid = [[dcf(base_path, w, g, net_cash, shares)["per_share"] for g in A["sensitivity"]["terminal_growth"]]
            for w in A["sensitivity"]["wacc"]]
    cells = {}
    for i, w in enumerate(A["sensitivity"]["wacc"]):
        for j, g in enumerate(A["sensitivity"]["terminal_growth"]):
            cells["%d-%d" % (round(w * 100), round(g * 100))] = won(grid[i][j])

    # ---- bridge from the August base DCF ----
    aug_path = A["august_annual_fcff"]["values"]
    b0 = dcf(aug_path, 0.09, 0.03, old["net_cash_trillion"], old["shares"])["per_share"]
    assert won(b0) == old["base_dcf"], "engine does not reproduce the August base DCF"
    b1 = dcf(base_path, 0.09, 0.03, old["net_cash_trillion"], old["shares"])["per_share"]
    b2 = dcf(base_path, 0.09, 0.03, net_cash, old["shares"])["per_share"]
    b3 = dcf(base_path, 0.09, 0.03, net_cash, shares)["per_share"]
    assert abs(b3 - out_s["base"]["per_share"]) < 1e-6
    bridge = [{"step": "August base DCF", "value": b0},
              {"step": "FCFF path rebased on 3Q26 actuals", "value": b1, "delta": b1 - b0},
              {"step": "Net cash 69.4T to the unrounded 30 Sep figure less post-quarter dividend and buyback", "value": b2, "delta": b2 - b1},
              {"step": "Shares 712,702,127 to the current count", "value": b3, "delta": b3 - b2}]

    # ---- events ----
    ev_out = []
    aug_q27 = sum(ab["base"]["fcff"][2:6])
    aug_old_path = annual_path(aug_q27, A["august_annual_fcff"])
    v_aug_path = dcf(aug_old_path, 0.09, 0.03, net_cash, shares)["per_share"]
    base_v = out_s["base"]["per_share"]
    scale = base_v / A["august_base_dcf_for_event_scaling"]
    for e in A["events"]:
        if e["method"] == "fact":
            delta = base_v - v_aug_path
        else:
            delta = e["august_delta"] * scale
        ev_out.append({"event_id": e["event_id"], "name": e["name"], "type": e["type"], "probability": e["probability"],
                       "lag_quarters": e["lag_quarters"], "delta_per_share": delta, "vs_price": delta / price,
                       "weighted_delta_per_share": delta * e["probability"], "note": e["note"]})

    # ---- validation ----
    warnings, checks = [], []
    prelim = [p["period"] for p in periods if "preliminary" in p["document_status"]]
    checks.append({"code": "PRELIMINARY_DATA", "flagged": bool(prelim),
                   "detail": "Periods from preliminary documents: %s" % (", ".join(prelim) or "none")})
    if prelim:
        warnings.append({"code": "PRELIMINARY_DATA", "text": "Periods taken from preliminary documents: %s." % ", ".join(prelim)})
    unaud = [p["period"] for p in periods if not p["document_status"].startswith("audited")]
    checks.append({"code": "NOT_ANNUAL_AUDITED", "flagged": bool(unaud), "detail": ", ".join(unaud)})
    if unaud:
        warnings.append({"code": "NOT_ANNUAL_AUDITED", "periods": unaud,
                         "text": "%s come from statutory quarterly or half-year filings, not annual audited accounts. The company's own 3Q26 release also calls its figures preliminary." % ", ".join(unaud)})
    ni_gt = [p for p in periods if p["net_income"] > p["revenue"]]
    checks.append({"code": "NET_INCOME_GT_REVENUE", "flagged": bool(ni_gt), "detail": ", ".join(p["period"] for p in ni_gt) or "none"})
    for p in ni_gt:
        warnings.append({"code": "NET_INCOME_GT_REVENUE", "period": p["period"], "ratio": p["net_income"] / p["revenue"],
                         "text": "%s net income (KRW %.4fT) is above revenue (KRW %.4fT), a ratio of %.2f. The filing carries it; the figure is not treated as recurring earnings." % (p["period"], p["net_income"], p["revenue"], p["net_income"] / p["revenue"])})
    a, b = periods[-2], periods[-1]
    qoq = {m: (b[m] / a[m] - 1) for m in ("revenue", "operating_profit", "net_income")}
    big = [m for m, v in qoq.items() if abs(v) > 1.0]
    checks.append({"code": "QOQ_GT_100_PERCENT", "flagged": bool(big),
                   "detail": "%s to %s: revenue %+.1f%%, operating profit %+.1f%%, net income %+.1f%%" % (a["period"], b["period"], qoq["revenue"] * 100, qoq["operating_profit"] * 100, qoq["net_income"] * 100)})
    if big:
        warnings.append({"code": "QOQ_GT_100_PERCENT", "text": "%s %s change over 100%%." % (b["period"], ", ".join(big))})
    src = {s["source_id"]: s for s in pack["sources"]}
    ps = src[snap["market_price_source_id"]]
    checks.append({"code": "DISCOVERY_TIER_PRICE", "flagged": ps["tier"] >= 3, "detail": "tier %d, %s" % (ps["tier"], ps["license_class"])})
    if ps["tier"] >= 3:
        warnings.append({"code": "DISCOVERY_TIER_PRICE", "text": "The share price (KRW %s, %s close) comes from a discovery-tier source (Yahoo Finance). It sets the price snapshot only and is not an audited fact." % ("{:,}".format(price), snap["date"])})
    applied = [i for i in pack["post_period_items"] if i["applied"]]
    checks.append({"code": "POST_PERIOD_ADJUSTMENTS", "flagged": bool(applied), "detail": "%d applied" % len(applied)})
    if applied:
        warnings.append({"code": "POST_PERIOD_ADJUSTMENTS",
                         "text": "Net cash and share count are 30 September figures adjusted for a declared dividend and the October part of a buyback. The buyback remainders are subtractions, not printed figures, and a 14.92 million share buyback still running to 28 January 2027 is not reflected."})
    checks.append({"code": "SHARE_COUNT_CROSS_CHECK", "flagged": False, "detail": "Reported 30 Sep outstanding less October buyback = %s; issued after cancellation less remaining treasury = %s; equal." % ("{:,}".format(shares), "{:,}".format(shares_check))})
    checks.append({"code": "AUGUST_REPRODUCTION", "flagged": False, "detail": "The engine reproduces the August base DCF KRW %s from the August inputs." % "{:,}".format(old["base_dcf"])})
    status = "review_required" if warnings else "passed"

    cf = pack["cash_flow_9m_2026"]
    capex9 = cf["capex_ppe"] + cf["capex_intangibles"]
    fcf9 = cf["operating_cash_flow"] - capex9
    ab0 = ab["base"]
    vs_aug = {"revenue_actual": actual_rev, "revenue_august": ab0["revenue"][0], "revenue_diff_pct": actual_rev / ab0["revenue"][0] - 1,
              "margin_actual": actual_margin, "margin_august": ab0["margin_pct"][0], "margin_diff_pp": actual_margin - ab0["margin_pct"][0]}
    base_conv = fc["base"]["fcff_conversion"]
    cash_conv = {"operating_cash_flow": cf["operating_cash_flow"], "capex": capex9, "free_cash_flow_9m": fcf9,
                 "operating_profit_9m": cf["operating_profit"], "fcf_to_operating_profit": fcf9 / cf["operating_profit"],
                 "dividends_received": cf["dividends_received_in_cfo"],
                 "base_assumed_conversion_min": min(base_conv), "base_assumed_conversion_max": max(base_conv)}
    rubric_total = sum(r["score"] for r in A["rubric"])
    market_ev = market_cap - net_cash
    res = {
        "as_of": snap["date"], "price_date": snap["date"], "price": price,
        "data_date": latest["period_end"], "filing_date": src["dart_3q26"]["published_at"],
        "shares": shares, "net_cash": net_cash,
        "net_cash_parts": {"cash": latest["cash"], "debt": latest["debt"], "net_cash_30sep": net_cash_30sep,
                           "dividend": div, "buyback_cash": bb_cash, "buyback_shares": bb_shares},
        "market_cap": market_cap, "market_ev": market_ev,
        "latest_period": {"period": latest["period"], "revenue": latest["revenue"], "operating_profit": latest["operating_profit"],
                          "net_income": latest["net_income"], "margin_pct": actual_margin},
        "august_2027": {"quarterly_fcff_sum": aug_q27, "annual_fcff": A["august_annual_fcff"]["values"][0]},
        "qoq": qoq, "vs_august": vs_aug, "cash_conversion": cash_conv,
        "price_change_since_august": price / old["price"] - 1, "august_price": old["price"],
        "forecast": fc, "base_rev_anchor": base_rev[0],
        "scenarios": out_s, "prob_weighted": prob_weighted, "prob_weighted_vs_price": prob_weighted / price - 1,
        "near_term_weighted": nt_weighted, "near_term_weighted_vs_price": nt_weighted / price - 1,
        "implied_fcff_yield": base_path[0] / market_ev,
        "sensitivity": {"wacc": A["sensitivity"]["wacc"], "terminal_growth": A["sensitivity"]["terminal_growth"],
                        "cells": cells, "old_cells": old["sensitivity"],
                        "changed_cells": [k for k in cells if cells[k] != old["sensitivity"][k]]},
        "bridge": bridge, "events": ev_out,
        "validation": {"status": status, "warnings": warnings, "checks": checks},
        "rubric": {"items": A["rubric"], "total": rubric_total, "missing_inputs": A["missing_inputs"]},
    }
    with open(os.path.join(HERE, "results.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, indent=2, ensure_ascii=False)
    print("status", status, "| warnings", len(warnings), "| base", won(out_s["base"]["per_share"]),
          "| bear", won(out_s["bear"]["per_share"]), "| bull", won(out_s["bull"]["per_share"]),
          "| weighted", won(prob_weighted), "| rubric", rubric_total)


if __name__ == "__main__":
    main()
