import json
from datetime import datetime, timezone
from pathlib import Path

import yfinance as yf


PROJECT_ROOT = Path(__file__).resolve().parents[2]

TICKER = "AAPL"
PERIOD = "10y"
INTERVAL = "1d"

RAW_DIR = PROJECT_ROOT / "data" / "raw" / "market_data" / TICKER

def main():
    ingestion_time = datetime.now(timezone.utc)

    print(f"Downloading {TICKER} market data...")

    stock = yf.Ticker(TICKER)

    df = stock.history(
        period=PERIOD,
        interval=INTERVAL,
        auto_adjust=False,
        actions=True,
    )

    if df.empty:
        raise RuntimeError("No market data returned by Yahoo Finance.")

    # Preserve the downloaded data as a raw CSV.
    df = df.reset_index()

    RAW_DIR.mkdir(parents=True, exist_ok=True)

    raw_path = RAW_DIR / "AAPL_daily_10y.csv"
    df.to_csv(raw_path, index=False)

    # Save ingestion metadata separately.
    metadata = {
        "ticker": TICKER,
        "source": "Yahoo Finance",
        "period": PERIOD,
        "interval": INTERVAL,
        "ingested_at_utc": ingestion_time.isoformat(),
        "row_count": len(df),
        "start_date": str(df.iloc[0]["Date"]),
        "end_date": str(df.iloc[-1]["Date"]),
    }

    metadata_path = RAW_DIR / "metadata.json"

    with open(metadata_path, "w") as file:
        json.dump(metadata, file, indent=4)

    # Basic validation.
    print("\nValidation")
    print("-" * 40)
    print(f"Rows downloaded: {len(df):,}")
    print(f"Duplicate dates: {df['Date'].duplicated().sum()}")
    print(f"Missing values:\n{df.isnull().sum()}")
    print(f"\nDate range: {df['Date'].min()} to {df['Date'].max()}")
    print(f"\nRaw data saved: {raw_path}")
    print(f"Metadata saved: {metadata_path}")


if __name__ == "__main__":
    main()