from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]

FILE = (
    PROJECT_ROOT
    / "data/processed/company_facts"
    / "0000320193"
    / "company_facts.parquet"
)

df = pd.read_parquet(FILE)

# 1. Inspect Apple's annual revenue observations.
revenue = df[
    (df["concept"] == "RevenueFromContractWithCustomerExcludingAssessedTax")
    & (df["form"] == "10-K")
    & (df["fiscal_period"] == "FY")
]

print("\nANNUAL REVENUE OBSERVATIONS")
print("-" * 60)

print(
    revenue[
        ["value", "unit", "start_date", "end_date",
         "filed_date", "accession_number"]
    ]
    .sort_values(["end_date", "filed_date"])
    .tail(15)
    .to_string(index=False)
)

# 2. Inspect balance-sheet observations.
assets = df[
    (df["concept"] == "Assets")
    & (df["form"] == "10-K")
]

print("\nANNUAL ASSETS OBSERVATIONS")
print("-" * 60)

print(
    assets[
        ["value", "unit", "end_date", "filed_date",
         "accession_number"]
    ]
    .sort_values(["end_date", "filed_date"])
    .tail(10)
    .to_string(index=False)
)

# 3. Check data types and value ranges.
print("\nDATA TYPE CHECK")
print("-" * 60)
print(df[["value", "start_date", "end_date", "filed_date"]].dtypes)

print("\nVALUE VALIDATION")
print("-" * 60)
print("Null values:", df["value"].isnull().sum())
print("Non-numeric values:", pd.to_numeric(df["value"], errors="coerce").isnull().sum())
print("Zero values:", (df["value"] == 0).sum())

# 4. Check filing types.
print("\nFILING DISTRIBUTION")
print("-" * 60)
print(df["form"].value_counts().to_string())