"""Checks data/OGDC_Nov2025_Nov2026.csv against the raw SCS Trade response. Changes nothing."""
import json, re
from pathlib import Path
import pandas as pd

D = Path(__file__).resolve().parent.parent / "data"
START, END = pd.Timestamp("2025-11-01"), pd.Timestamp("2026-11-30")
df = pd.read_csv(D / "OGDC_Nov2025_Nov2026.csv", parse_dates=["DATE"])
data = json.loads((D / "scstrade_raw_response.json").read_text(encoding="utf-8-sig"))["d"]
raw = pd.DataFrame(json.loads(data) if isinstance(data, str) else data)
col = "trading_Date" if "trading_Date" in raw else "date"
def pk(v):
    m = re.search(r"/Date\((-?\d+)", str(v))
    return pd.to_datetime(int(m[1]), unit="ms", utc=True).tz_convert("Asia/Karachi").tz_localize(None) if m else pd.to_datetime(v)
rd = raw[col].map(pk); day = rd.dt.normalize(); c = df.DATE.dt.normalize()
show = lambda s: [str(x.date()) for x in s]

print("Raw rows:", len(raw), "| columns:", list(raw.columns)); print("Raw first row:", raw.iloc[0].to_dict())
if "trading_symbol" in raw: print("Symbols:", raw.trading_symbol.unique())
print("Raw range:", rd.min(), "to", rd.max(), "| times of day:", sorted(set(rd.dt.time.astype(str))))
print("Raw duplicate dates:", show(day[day.duplicated()]))
print("CSV rows:", len(df), "|", c.min().date(), "to", c.max().date(), "| columns:", list(df.columns))
print("In period in raw but missing from CSV:", show(sorted(set(day[(day >= START) & (day <= END)]) - set(c))))
print("Sorted:", df.DATE.is_monotonic_increasing, "| duplicate days:", int(c.duplicated().sum()), "| missing values:", int(df.isna().sum().sum()))
print("Weekend rows:", show(c[c.dt.day_of_week > 4]))
p = df[["OPEN", "HIGH", "LOW", "CLOSE"]]
print("Zero or negative prices:", int((p <= 0).any(axis=1).sum()), "| zero volume:", show(c[df.VOLUME <= 0]))
print("High is not the highest:", show(c[df.HIGH < p.max(axis=1)]), "| low is not the lowest:", show(c[df.LOW > p.min(axis=1)]))
ch = df.CLOSE.pct_change(); print("Moves above 7.5%:", [(str(c[i].date()), f"{ch[i]:.1%}") for i in df.index[ch.abs() > .075]])
print("Repeated closes in a row:", show(c[(ch == 0)]))
print("Weekdays without trading (holidays or missing):", show(pd.bdate_range(START, END).difference(pd.DatetimeIndex(c))))
print("Days per month:", c.dt.to_period("M").value_counts().sort_index().to_dict())
print("Close range:", df.CLOSE.min(), "to", df.CLOSE.max())
