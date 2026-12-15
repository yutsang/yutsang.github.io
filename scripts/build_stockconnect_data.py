#!/usr/bin/env python3
"""Build data/stockconnect-latest.json from HKEX's public Stock Connect
daily statistics widget.

Source (per calendar day, public, no auth):
  https://www.hkex.com.hk/eng/csm/DailyStat/data_tab_daily_{YYYYMMDD}e.js
  A JS assignment `tabData = [...]` covering four channels for that date:
  SSE Northbound, SSE Southbound, SZSE Northbound, SZSE Southbound.
  Non-trading days (weekends/holidays) 404. Verified same-day publication:
  the file's Last-Modified is consistently ~17:27-17:30 HKT on the trading
  date itself (checked across several days), i.e. shortly after the 16:00
  HKT market close — this is same-day data, unlike CBBC's next-morning O/S.

"Southbound" = mainland money buying HK stocks — what HK commentary calls
北水 ("northern water"). "Northbound" = HK/international money buying
Shanghai/Shenzhen stocks.

Besides data/stockconnect-latest.json (last 30 trading days only), every run
merges the southbound daily totals it loaded into data/stockconnect-history.json,
which keeps growing. The daily files only exist from 20 May 2026 (earlier days
404), and a few published files are blank (30 Oct and 27 Nov 2026), so the same
file also keeps HKEX's official monthly southbound totals
  https://www.hkex.com.hk/eng/csm/MonthlyStat/data_tab_monthly_{YYYYMM}e.js
which cover whole months (published after month end). A year-to-date figure is
the monthly totals plus the daily rows of any month not yet published.
The run only looks back ~45 days and 2 months; older history needs a backfill:
  python3 scripts/build_stockconnect_data.py --backfill-from 2026-01-01

Dev usage (offline, reads cached *.js named YYYYMMDD.js in a directory):
  python3 scripts/build_stockconnect_data.py --dir /path/to/cached/days
"""
import argparse
import json
import re
import sys
import time
import urllib.request
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

URL = "https://www.hkex.com.hk/eng/csm/DailyStat/data_tab_daily_{}e.js"
MONTH_URL = "https://www.hkex.com.hk/eng/csm/MonthlyStat/data_tab_monthly_{}e.js"
LOOKBACK_CALENDAR_DAYS = 45   # enough to find TREND_DAYS trading days
TREND_DAYS = 30
TOP_WINDOW_DAYS = 10
TOP_N = 10


def http_get(url: str) -> bytes | None:
    req = urllib.request.Request(url, headers={
        "User-Agent": "Mozilla/5.0 (personal educational project; ytsang.com)",
    })
    try:
        return urllib.request.urlopen(req, timeout=20).read()
    except Exception:
        return None


def http_last_modified(url: str) -> str | None:
    req = urllib.request.Request(url, method="HEAD", headers={
        "User-Agent": "Mozilla/5.0 (personal educational project; ytsang.com)",
    })
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.headers.get("Last-Modified")
    except Exception:
        return None


def parse_day(raw: bytes):
    """One day's tabData -> {market_name: {turnover, buy, sell, trades, top10}}"""
    txt = raw.decode("utf-8", errors="replace")
    txt = re.sub(r"^\s*tabData\s*=\s*", "", txt.strip())
    txt = txt.rstrip(";\n ")
    entries = json.loads(txt)

    def num(s):
        try:
            return float(s.replace(",", ""))
        except (ValueError, AttributeError):
            return 0.0

    out = {}
    for e in entries:
        market = e["market"]
        trading = {}
        top10 = []
        for block in e.get("content", []):
            t = block["table"]
            schema = t["schema"][0]
            rows = [r["td"][0] for r in t["tr"]]
            if t["classname"] == "tradingTable":
                trading = {schema[i]: num(rows[i][0]) for i in range(len(schema))}
            elif t["classname"] == "top10Table":
                for row in rows:
                    rec = dict(zip(schema, row))
                    top10.append(rec)
        out[market] = {"trading": trading, "top10": top10, "date": e["date"]}
    return out


def load_days(cache_dir: str | None, since: str | None = None):
    """-> (days, blanks). `blanks` are dates whose file exists (HTTP 200) but
    is empty or unreadable even after retries: HKEX published a blank file
    for a trading day (30 Oct and 27 Nov 2026). Holidays and weekends are
    not blanks: they 404 or parse with tradingDay 0."""
    days, blanks = {}, set()
    if cache_dir:
        for p in sorted(Path(cache_dir).glob("*.js")):
            parsed = parse_day(p.read_bytes())
            any_market = next(iter(parsed.values()))
            days[any_market["date"]] = parsed
        return days, blanks

    d = datetime.now(timezone.utc) + timedelta(hours=8)   # today in HKT
    tried = 0
    if since:
        # backfill: every calendar day back to `since`; non-trading days 404
        floor = datetime.strptime(since, "%Y-%m-%d")
        limit = (d.replace(tzinfo=None) - floor).days + 1
        keep_going = lambda: tried < limit
    else:
        keep_going = lambda: len(days) < TREND_DAYS + 2 and tried < LOOKBACK_CALENDAR_DAYS
    while keep_going():
        ds = d.strftime("%Y%m%d")
        raw = http_get(URL.format(ds))
        for attempt in range(3):          # an occasional 200 comes back empty
            if raw is None:               # 404: not a trading day
                break
            try:
                if not raw.strip():
                    raise ValueError("empty file")
                parsed = parse_day(raw)
                days[list(parsed.values())[0]["date"]] = parsed
                break
            except Exception as e:
                if attempt == 2:
                    blanks.add(d.strftime("%Y-%m-%d"))
                    print(f"warn: no usable file for {ds}: {e}", file=sys.stderr)
                else:
                    time.sleep(2)
                    raw = http_get(URL.format(ds))
        d -= timedelta(days=1)
        tried += 1
    return days, blanks


def trading_dates(days: dict, extra: dict) -> list:
    """The last TREND_DAYS trading days. A trading day is one with southbound
    turnover; `extra` supplies days whose own file was unusable."""
    ok = []
    for dt, day in days.items():
        t = [day.get(k, {}).get("trading", {}) for k in ("SSE Southbound", "SZSE Southbound")]
        if sum(x.get("Buy Turnover", 0) + x.get("Sell Turnover", 0) for x in t) > 0:
            ok.append(dt)
    return sorted(set(ok) | set(extra))[-TREND_DAYS:]


def southbound(days: dict, sse_key: str, szse_key: str, extra: dict | None = None):
    """Southbound tables carry a Buy/Sell split -> net flow is meaningful.
    top10Table amounts are raw currency; tradingTable amounts are in
    currency-millions. Normalise everything to millions for display."""
    extra = extra or {}
    dates = trading_dates(days, extra)
    trend = []
    derived = []
    exch_latest = {"SSE": {"buy": 0.0, "sell": 0.0}, "SZSE": {"buy": 0.0, "sell": 0.0}}
    top_agg = defaultdict(lambda: {"name": "", "buy": 0.0, "sell": 0.0, "days": 0})

    for idx, dt in enumerate(dates):
        if dt not in days:
            # file unusable: totals come from the stored history (or are derived)
            e = extra[dt]
            trend.append([dt[5:], e[1], e[2], e[3]])
            if e[5]:
                derived.append(dt[5:])
            continue
        day = days[dt]
        sse = day.get(sse_key, {}).get("trading", {})
        szse = day.get(szse_key, {}).get("trading", {})
        buy = sse.get("Buy Turnover", 0) + szse.get("Buy Turnover", 0)
        sell = sse.get("Sell Turnover", 0) + szse.get("Sell Turnover", 0)
        trend.append([dt[5:], round(buy - sell, 1), round(buy, 1), round(sell, 1)])

        if idx == len(dates) - 1:
            exch_latest["SSE"] = {"buy": sse.get("Buy Turnover", 0), "sell": sse.get("Sell Turnover", 0)}
            exch_latest["SZSE"] = {"buy": szse.get("Buy Turnover", 0), "sell": szse.get("Sell Turnover", 0)}

        if idx >= len(dates) - TOP_WINDOW_DAYS:
            for mkey in (sse_key, szse_key):
                for rec in day.get(mkey, {}).get("top10", []):
                    code = rec.get("Stock Code", "").strip()
                    if not code:
                        continue
                    a = top_agg[code]
                    a["name"] = rec.get("Stock Name", "").title()
                    a["buy"] += num_field(rec, "Buy Turnover") / 1e6
                    a["sell"] += num_field(rec, "Sell Turnover") / 1e6
                    a["days"] += 1

    ranked = sorted(top_agg.items(), key=lambda kv: -(kv[1]["buy"] - kv[1]["sell"]))
    picks = ranked[:TOP_N] + (ranked[-TOP_N:] if len(ranked) > TOP_N else [])
    seen, dedup = set(), []
    for code, v in picks:
        if code not in seen:
            seen.add(code)
            dedup.append([code, v["name"], round(v["buy"] - v["sell"], 1),
                          round(v["buy"], 1), round(v["sell"], 1), v["days"]])
    dedup.sort(key=lambda r: -r[2])

    latest = trend[-1] if trend else [None, 0, 0, 0]
    return {
        "currency": "HKD",
        "trend": trend,
        "latest": {"date": dates[-1] if dates else None, "net": latest[1], "buy": latest[2], "sell": latest[3]},
        "by_exchange": [
            ["SSE", round(exch_latest["SSE"]["buy"]), round(exch_latest["SSE"]["sell"])],
            ["SZSE", round(exch_latest["SZSE"]["buy"]), round(exch_latest["SZSE"]["sell"])],
        ],
        "top_stocks": dedup,
        "window_days": min(TOP_WINDOW_DAYS, len(dates)),
        # mm-dd labels in `trend` whose figures were derived (monthly total minus the
        # other days) because HKEX published a blank file for that day
        "derived": derived,
    }


def northbound(days: dict, sse_key: str, szse_key: str, extra: dict | None = None):
    """Northbound tables have no buy/sell split (HKEX schema: Total
    Turnover, Total Trade Count, DQB, ETF Turnover) — DQB is a sentinel
    (999,999,999 = no binding daily quota), not usable data. Only a
    turnover trend is meaningful here."""
    extra = extra or {}
    dates = trading_dates(days, extra)
    trend = []
    for dt in dates:
        if dt not in days:
            if extra[dt][4] is not None:
                trend.append([dt[5:], extra[dt][4]])
            continue
        day = days[dt]
        sse = day.get(sse_key, {}).get("trading", {})
        szse = day.get(szse_key, {}).get("trading", {})
        total = sse.get("Total Turnover", 0) + szse.get("Total Turnover", 0)
        trend.append([dt[5:], round(total, 1)])
    latest = trend[-1] if trend else [None, 0]
    return {
        "currency": "RMB",
        "trend": trend,
        "latest": {"date": dates[-1] if dates else None, "turnover": latest[1]},
        "derived": [dt[5:] for dt in dates if dt not in days and extra[dt][5]],
    }


def parse_month(raw: bytes):
    """One month's file -> (southbound buy, southbound sell in HKD million,
    northbound total turnover in RMB million), SSE + SZSE."""
    txt = re.sub(r"^\s*tabData\s*=\s*", "", raw.decode("utf-8", errors="replace").strip())
    buy = sell = nb = 0.0
    found = nfound = 0
    for e in json.loads(txt.rstrip(";\n ")):
        south = "Southbound" in e["market"]
        north = "Northbound" in e["market"]
        if not (south or north):
            continue
        for block in e.get("content", []):
            t = block["table"]
            if t["classname"] != "tradingTable":
                continue
            schema = t["schema"][0]
            rows = [r["td"][0] for r in t["tr"]]
            if south:
                buy += float(rows[schema.index("Buy Turnover") + 1][0].replace(",", ""))
                sell += float(rows[schema.index("Sell Turnover") + 1][0].replace(",", ""))
                found += 1
            else:
                nb += float(rows[schema.index("Total Turnover") + 1][0].replace(",", ""))
                nfound += 1
    if found != 2 or nfound != 2:
        raise ValueError(f"expected 2 southbound and 2 northbound tables, found {found} and {nfound}")
    return buy, sell, nb


def load_months(months: list[str]) -> dict:
    """['YYYY-MM', ...] -> {month: (buy, sell, nb)} for months HKEX has published."""
    out = {}
    for m in months:
        raw = http_get(MONTH_URL.format(m.replace("-", "")))
        for attempt in range(3):
            if not raw or not raw.strip():
                break
            try:
                out[m] = parse_month(raw)
                break
            except Exception as e:
                if attempt == 2:
                    print(f"warn: monthly parse failed for {m}: {e}", file=sys.stderr)
                else:
                    time.sleep(2)
                    raw = http_get(MONTH_URL.format(m.replace("-", "")))
    return out


def day_totals(day: dict):
    """One parsed day -> (southbound buy, sell, northbound total), millions."""
    def t(key):
        return day.get(key, {}).get("trading", {})
    buy = t("SSE Southbound").get("Buy Turnover", 0) + t("SZSE Southbound").get("Buy Turnover", 0)
    sell = t("SSE Southbound").get("Sell Turnover", 0) + t("SZSE Southbound").get("Sell Turnover", 0)
    nb = t("SSE Northbound").get("Total Turnover", 0) + t("SZSE Northbound").get("Total Turnover", 0)
    return buy, sell, nb


def _row(key, buy, sell, nb):
    return [key, round(buy - sell, 1), round(buy, 1), round(sell, 1),
            None if nb is None else round(nb, 1)]


def read_history(path: Path):
    """-> (days, months, derived), each {key: [key, net, buy, sell, nb]}.
    Rows written before northbound was added have no fifth column."""
    out = ({}, {}, {})
    if path.exists():
        try:
            old = json.loads(path.read_text(encoding="utf-8"))
        except Exception as e:
            sys.exit(f"cannot read existing {path.name}: {e}")
        for target, name in zip(out, ("days", "months", "derived")):
            for r in old.get(name, []):
                target[r[0]] = (list(r) + [None])[:5]
    return out


def update_history(days: dict, blanks: set, path: Path, months: dict | None = None):
    """Merge the days just loaded into the running history (HKD million for
    southbound, RMB million for northbound turnover) and return
    (days added, history days, history months, derived).

    A day is recorded once its file is usable and southbound turnover is above
    zero. Days when the channel was closed are left out, not stored as zero.

    `derived`: a trading day whose file is blank has no daily figure. When
    HKEX's monthly total for that month is published and that is the only
    unresolved blank day in the month, the day is the monthly total minus all
    other days stored for the month. These rows are kept apart from the real
    ones, flagged, and dropped as soon as a real file for the day turns up."""
    hist, mhist, derived = read_history(path)
    for mo, (buy, sell, nb) in (months or {}).items():
        mhist[mo] = _row(mo, buy, sell, nb)
    added = 0
    for dt in sorted(days):
        buy, sell, nb = day_totals(days[dt])
        if buy + sell <= 0:
            continue
        if dt not in hist:
            added += 1
        hist[dt] = _row(dt, buy, sell, nb)
    for dt in list(derived):
        if dt in hist:
            del derived[dt]
    unresolved = sorted(b for b in blanks if b not in hist)
    by_month = defaultdict(list)
    for b in unresolved:
        by_month[b[:7]].append(b)
    for mo, blank_days in by_month.items():
        if len(blank_days) != 1 or mo not in mhist:
            continue
        rest = [r for k, r in hist.items() if k[:7] == mo]
        buy = mhist[mo][2] - sum(r[2] for r in rest)
        sell = mhist[mo][3] - sum(r[3] for r in rest)
        nb = None
        if mhist[mo][4] is not None and all(r[4] is not None for r in rest):
            nb = mhist[mo][4] - sum(r[4] for r in rest)
        if buy > 0 and sell > 0 and (nb is None or nb > 0):
            derived[blank_days[0]] = _row(blank_days[0], buy, sell, nb)
    out = {"unit": "HKD million (southbound), RMB million (northbound turnover)",
           "columns": ["date", "net", "buy", "sell", "northbound"],
           "days": [hist[k] for k in sorted(hist)],
           "months": [mhist[k] for k in sorted(mhist)],
           "derived": [derived[k] for k in sorted(derived)]}
    path.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")) + "\n",
                    encoding="utf-8")
    return added, hist, mhist, derived


def num_field(rec: dict, key: str) -> float:
    try:
        return float(rec.get(key, "0").replace(",", ""))
    except (ValueError, AttributeError):
        return 0.0


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", help="directory of cached YYYYMMDD.js files (dev/offline)")
    ap.add_argument("--backfill-from", metavar="YYYY-MM-DD",
                    help="fetch every calendar day from this date to add to the history")
    a = ap.parse_args()

    days, blanks = load_days(a.dir, a.backfill_from)
    if not days:
        sys.exit("no Stock Connect data retrieved")

    root = Path(__file__).resolve().parent.parent
    hist_path = root / "data" / "stockconnect-history.json"
    if a.dir:
        months = {}
    else:
        first = (a.backfill_from or "")[:7]
        now_hk = datetime.now(timezone.utc) + timedelta(hours=8)
        wanted, y, m = [], now_hk.year, now_hk.month
        for _ in range(2 if not first else 24):
            wanted.append(f"{y:04d}-{m:02d}")
            y, m = (y, m - 1) if m > 1 else (y - 1, 12)
            if first and wanted[-1] <= first:
                break
        months = load_months(sorted(wanted))
    added, hist, mhist, derived = update_history(days, blanks, hist_path, months)

    # days whose own file was unusable today: real totals from the stored history
    # if there are any, else the derived ones (flagged in the output)
    extra = {dt: r + [False] for dt, r in hist.items() if dt not in days}
    for dt, r in derived.items():
        if dt not in days and dt not in extra:
            extra[dt] = r + [True]

    latest_date = max(days)
    published_at = None
    if not a.dir:
        published_at = http_last_modified(URL.format(latest_date.replace("-", "")))

    sb = southbound(days, "SSE Southbound", "SZSE Southbound", extra)
    out = {
        "generated": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "published_at": published_at,   # Last-Modified of the latest day's file, e.g. same-day ~17:30 HKT
        "trading_days": trading_dates(days, extra),
        "southbound": sb,
        "northbound": northbound(days, "SSE Northbound", "SZSE Northbound", extra),
    }
    dest = root / "data" / "stockconnect-latest.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")

    print(f"stockconnect-history.json: monthly totals for {', '.join(sorted(months)) or 'none'}")
    print(f"stockconnect-history.json: {added} days added, {len(hist)} in total, "
          f"{len(derived)} derived day(s) {sorted(derived)}")
    print(f"{dest.name}: {len(out['trading_days'])} trading days, "
          f"latest {sb['latest']['date']}, southbound net {sb['latest']['net']:+.1f}m, "
          f"derived in window: {sb['derived']}")


if __name__ == "__main__":
    main()
