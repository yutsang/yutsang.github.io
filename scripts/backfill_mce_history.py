#!/usr/bin/env python3
"""One-off: fill data/mce-history.json from HKEX's monthly CBBC files.

Reads CBBC{MM}.zip for each month given (default: January to the current
month) and records, per trading day, how many distinct CBBC were called
(MCE=Y on their Last Trading Date). The daily pipeline keeps the series
growing afterwards (build_cbbc_data.py).

  python3 scripts/backfill_mce_history.py            # download Jan..now
  python3 scripts/backfill_mce_history.py --dir DIR  # use DIR/CBBC01.zip ...
"""
import argparse
import io
import sys
import zipfile
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_cbbc_data as b  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir")
    ap.add_argument("--months", nargs="*", type=int)
    a = ap.parse_args()
    months = a.months or list(range(1, datetime.now(timezone.utc).month + 1))
    calls, trade_dates = defaultdict(set), set()
    for m in months:
        if a.dir:
            raw = (Path(a.dir) / f"CBBC{m:02d}.zip").read_bytes()
        else:
            raw = b.http_get(b.MONTHLY.format(m))
        if not raw:
            print(f"month {m:02d}: not available, skipped", file=sys.stderr)
            continue
        z = zipfile.ZipFile(io.BytesIO(raw))
        for n in z.namelist():
            c, t = b.parse_mce_calls(z.read(n).decode("utf-16"))
            for d, codes in c.items():
                calls[d] |= codes
            trade_dates |= t
        print(f"month {m:02d}: {len(t)} trading days read")
    root = Path(__file__).resolve().parent.parent
    added, total = b.update_mce_history(root / "data" / "mce-history.json", calls, trade_dates)
    print(f"mce-history.json: {added} days added, {total} in total")


if __name__ == "__main__":
    main()
