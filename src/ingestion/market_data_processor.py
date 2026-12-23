from datetime import datetime, timezone
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[2]

TICKER = "AAPL"

RAW_FILE = (
    PROJECT_ROOT
    / "data/raw/market_data"
    / TICKER
    / "AAPL_daily_10y.csv"
)

OUTPUT_DIR = (
    PROJECT_ROOT
    / "data/processed/market_data"
    / TICKER
)

def main():
    print(f"Processing {TICKER} market data...")

    df = pd.read_csv(RAW_FILE)

    # Standardize column names.
    df = df.rename(columns={
        "Date": "trade_date",
        "Open": "open",
        "High": "high",
        "Low": "low",
        "Close": "close",
        "Adj Close": "adj_close",
        "Volume": "volume",
        "Dividends": "dividends",
        "Stock Splits": "stock_splits",
    })

    # Convert timestamps to date only.
    df["trade_date"] = pd.to_datetime(
        df["trade_date"], utc=True
    ).dt.date

    # Add data lineage fields.
    df["ticker"] = TICKER
    df["source"] = "Yahoo Finance"
    df["ingested_at_utc"] = datetime.now(
        timezone.utc
    ).isoformat()

    # Set a consistent column order.
    columns = [
        "ticker",
        "trade_date",
        "open",
        "high",
        "low",
        "close",
        "adj_close",
        "volume",
        "dividends",
        "stock_splits",
        "source",
        "ingested_at_utc",
    ]

    df = df[columns]

    # Basic quality checks.
    if df["trade_date"].duplicated().any():
        raise ValueError("Duplicate trading dates found.")

    if df[["open", "high", "low", "close", "volume"]].isnull().any().any():
        raise ValueError("Missing values found in required columns.")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    output_file = OUTPUT_DIR / "daily_prices.parquet"

    df.to_parquet(output_file, index=False)

    # Read back to verify the Parquet file.
    verified = pd.read_parquet(output_file)

    print("\nSilver layer validation")
    print("-" * 40)
    print(f"Rows: {len(verified):,}")
    print(f"Columns: {list(verified.columns)}")
    print(f"Duplicate dates: {verified['trade_date'].duplicated().sum()}")
    print(f"File size: {output_file.stat().st_size:,} bytes")
    print(f"Saved: {output_file}")

    print("\nSample records:")
    print(verified.head(3).to_string(index=False))


if __name__ == "__main__":
    main()