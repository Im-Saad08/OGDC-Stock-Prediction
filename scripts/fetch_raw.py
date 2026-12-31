"""Same SCS Trade request as download_ogdc.py, using only built-in Python. Saves the untouched response.
Run with the word "december" to fetch December 2026 into a separate file (forecast check only)."""
import json, sys, urllib.request
from pathlib import Path

DEC = "december" in sys.argv
START, END = ("2026-12-01", "2026-12-31") if DEC else ("2025-11-01", "2026-11-30")
OUT = Path(__file__).resolve().parent.parent / "data" / ("scstrade_raw_december.json" if DEC else "scstrade_raw_response.json")
PAGE = "https://www.scstrade.com/MarketStatistics/MS_HistoricalPrices.aspx"
payload = {"par": "OGDC", "date1": START, "date2": END, "page": 1, "rows": 1000,
           "sidx": "date", "sord": "asc", "_search": False}
req = urllib.request.Request(PAGE + "/chart", data=json.dumps(payload).encode(), headers={
    "User-Agent": "Mozilla/5.0", "Content-Type": "application/json; charset=UTF-8",
    "X-Requested-With": "XMLHttpRequest", "Referer": PAGE})
with urllib.request.urlopen(req, timeout=50) as r:
    body = r.read(); print("HTTP", r.status, r.headers.get("Content-Type"), len(body), "bytes")
data = json.loads(body)["d"]
data = json.loads(data) if isinstance(data, str) else data
print("Records:", len(data)); print("First:", data[0]); print("Last:", data[-1])
OUT.write_bytes(body)
