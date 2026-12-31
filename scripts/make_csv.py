"""Turns the saved SCS Trade response into OGDC_Nov2025_Nov2026.csv, with the same rules as download_ogdc.py. Built-in Python only.
Run with the word "december" for the separate December file."""
import csv, json, re, sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

D = Path(__file__).resolve().parent.parent / "data"
DEC = "december" in sys.argv
SRC, DST = ("scstrade_raw_december.json", "ogdc_dec_raw.csv") if DEC else ("scstrade_raw_response.json", "OGDC_Nov2025_Nov2026.csv")
FIRST, LAST = (date(2026, 12, 1), date(2026, 12, 31)) if DEC else (date(2025, 11, 1), date(2026, 11, 30))
data = json.loads((D / SRC).read_text(encoding="utf-8-sig"))["d"]
data = json.loads(data) if isinstance(data, str) else data
PKT = timezone(timedelta(hours=5))
rows, change = {}, {}
for r in data:
    d = datetime.fromtimestamp(int(re.search(r"/Date\((\d+)", r["trading_Date"])[1]) / 1000, PKT)
    assert (d.hour, d.minute) == (0, 0), f"unexpected time of day {d}"
    v = [r[f"trading_{k}"] for k in ("open", "high", "low", "close", "vol")]
    assert all(isinstance(x, (int, float)) for x in v), f"missing value {r}"
    assert d.date() not in rows, f"duplicate date {d.date()}"
    if FIRST <= d.date() <= LAST: rows[d.date()], change[d.date()] = v, r["trading_change"]
with open(D / DST, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["DATE", "OPEN", "HIGH", "LOW", "CLOSE", "VOLUME"])
    for d in sorted(rows): w.writerow([d, *rows[d]])
print(f"{len(data)} records received, {len(rows)} saved to {DST}")

# On some days the site's "change" is larger than close minus previous close. The likely reason is a dividend
# (the reference price is lowered on the ex-dividend date). The difference is saved as an INFERRED amount.
if not DEC:
    days = sorted(rows); found = []
    for a, b in zip(days, days[1:]):
        gap = round(change[b] - (rows[b][3] - rows[a][3]), 2)
        if abs(gap) > 0.011: found.append((b, gap))
    with open(D / "inferred_dividends.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["DATE", "PKR_PER_SHARE"]); w.writerows(found)
    print("Inferred dividends:", [(str(d), g) for d, g in found])
