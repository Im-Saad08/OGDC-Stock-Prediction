import re
import json
import requests
import pandas as pd
from datetime import datetime

# ============================================================
# OGDC HISTORICAL STOCK DATA DOWNLOADER
# Period: November 2025 - November 2026
# Source: SCS Trade
# ============================================================

SYMBOL = "OGDC"
START_DATE = "2025-11-01"
END_DATE = "2026-11-30"

URL = (
    "https://www.scstrade.com/"
    "MarketStatistics/MS_HistoricalPrices.aspx/chart"
)

CSV_FILE = "OGDC_Nov2025_Nov2026.csv"
EXCEL_FILE = "OGDC_Nov2025_Nov2026.xlsx"

# Request parameters
payload = {
    "par": SYMBOL,
    "date1": START_DATE,
    "date2": END_DATE,
    "page": 1,
    "rows": 1000,
    "sidx": "date",
    "sord": "asc",
    "_search": False
}

# Request headers
headers = {
    "User-Agent": "Mozilla/5.0",
    "Content-Type": "application/json; charset=UTF-8",
    "X-Requested-With": "XMLHttpRequest",
    "Referer": (
        "https://www.scstrade.com/"
        "MarketStatistics/MS_HistoricalPrices.aspx"
    )
}


def parse_dotnet_date(value):
    """Convert .NET JSON date format into Pakistan local date."""

    if pd.isna(value):
        return pd.NaT

    match = re.search(r"/Date\((\d+)", str(value))

    if match:
        timestamp = int(match.group(1))

        return (
            pd.to_datetime(timestamp, unit="ms", utc=True)
            .tz_convert("Asia/Karachi")
            .tz_localize(None)
        )

    return pd.to_datetime(value, errors="coerce")


def main():

    print("Downloading OGDC historical stock data...")
    print(f"Symbol: {SYMBOL}")
    print(f"Period: {START_DATE} to {END_DATE}")

    response = requests.post(
        URL,
        json=payload,
        headers=headers,
        timeout=60
    )

    response.raise_for_status()

    result = response.json()

    # SCS Trade returns data inside the 'd' field
    data = result.get("d")

    if isinstance(data, str):
        data = json.loads(data)

    if not isinstance(data, list) or len(data) == 0:
        raise ValueError(
            "No historical records returned. "
            "The endpoint response may have changed."
        )

    df = pd.DataFrame(data)

    print(f"\nDownloaded records: {len(df)}")
    print("Original columns:", df.columns.tolist())

    # Convert date
    if "trading_Date" in df.columns:
        df["DATE"] = df["trading_Date"].apply(
            parse_dotnet_date
        )
    elif "date" in df.columns:
        df["DATE"] = pd.to_datetime(
            df["date"], errors="coerce"
        )
    else:
        raise ValueError("Date column not found in response.")

    # Rename price columns
    column_mapping = {
        "trading_open": "OPEN",
        "trading_high": "HIGH",
        "trading_low": "LOW",
        "trading_close": "CLOSE",
        "trading_vol": "VOLUME"
    }

    df.rename(columns=column_mapping, inplace=True)

    required_columns = [
        "DATE", "OPEN", "HIGH",
        "LOW", "CLOSE", "VOLUME"
    ]

    missing = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing:
        raise ValueError(
            f"Missing expected columns: {missing}"
        )

    # Keep required columns
    df = df[required_columns].copy()

    # Clean numeric columns
    numeric_columns = [
        "OPEN", "HIGH", "LOW", "CLOSE", "VOLUME"
    ]

    for col in numeric_columns:
        df[col] = pd.to_numeric(
            df[col], errors="coerce"
        )

    # Remove invalid dates and sort chronologically
    df.dropna(subset=["DATE"], inplace=True)
    df.sort_values("DATE", inplace=True)

    # Remove duplicate dates, if any
    df.drop_duplicates(
        subset=["DATE"], keep="last", inplace=True
    )

    # Restrict to requested period
    df = df[
        (df["DATE"] >= pd.Timestamp(START_DATE))
        & (df["DATE"] <= pd.Timestamp(END_DATE))
    ].copy()

    df.reset_index(drop=True, inplace=True)

    # Final validation
    if df.empty:
        raise ValueError("Dataset is empty after cleaning.")

    if df[numeric_columns].isna().any().any():
        raise ValueError(
            "Missing numeric values detected. "
            "Inspect the source data before proceeding."
        )

    # Save CSV and Excel
    df.to_csv(CSV_FILE, index=False)

    try:
        df.to_excel(EXCEL_FILE, index=False)
        print(f"Excel saved: {EXCEL_FILE}")
    except ImportError:
        print("Excel export skipped: install openpyxl if needed.")

    # Summary
    print("\n========== DOWNLOAD SUMMARY ==========")
    print("Company:", SYMBOL)
    print("Total records:", len(df))
    print("First date:", df["DATE"].min().date())
    print("Last date:", df["DATE"].max().date())
    print("CSV saved:", CSV_FILE)

    print("\nFirst five records:")
    print(df.head().to_string(index=False))

    print("\nLast five records:")
    print(df.tail().to_string(index=False))

    print("\nDownload and processing completed.")


if __name__ == "__main__":
    main()
