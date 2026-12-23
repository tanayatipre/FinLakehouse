import os
import json
from pathlib import Path
import requests
from dotenv import load_dotenv

load_dotenv()

SEC_USER_AGENT = os.getenv("SEC_USER_AGENT")
print("Loaded User-Agent:", repr(SEC_USER_AGENT))

if not SEC_USER_AGENT or "@" not in SEC_USER_AGENT:
    raise ValueError("Please configure SEC_USER_AGENT in your .env file")

HEADERS = {
    "User-Agent": SEC_USER_AGENT,
    "Accept-Encoding": "gzip, deflate",
}

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_DIR = PROJECT_ROOT / "data" /  "raw" / "sec_filings"

def get_company_cik(ticker):
    """Find a company's CIK using its stock ticker."""

    url = "https://www.sec.gov/files/company_tickers.json"

    response = requests.get(url, headers=HEADERS, timeout=30)
    response.raise_for_status()

    companies = response.json()

    for company in companies.values():
        if company["ticker"].upper() == ticker.upper():
            return str(company["cik_str"]).zfill(10)

    raise ValueError(f"Company not found: {ticker}")


def get_latest_10k(cik):
    """Retrieve the latest 10-K filing metadata."""

    url = f"https://data.sec.gov/submissions/CIK{cik}.json"

    response = requests.get(url, headers=HEADERS, timeout=30)
    response.raise_for_status()

    data = response.json()
    filings = data["filings"]["recent"]

    for index, form in enumerate(filings["form"]):
        if form == "10-K":
            return {
                "form": form,
                "filing_date": filings["filingDate"][index],
                "accession_number": filings["accessionNumber"][index],
                "primary_document": filings["primaryDocument"][index],
            }

    raise ValueError("No recent 10-K filing found.")


def download_filing(cik, filing):
    """Download the original filing HTML."""

    accession = filing["accession_number"]
    accession_clean = accession.replace("-", "")

    url = (
        f"https://www.sec.gov/Archives/edgar/data/"
        f"{int(cik)}/{accession_clean}/"
        f"{filing['primary_document']}"
    )

    response = requests.get(url, headers=HEADERS, timeout=60)
    response.raise_for_status()

    company_dir = DATA_DIR / cik
    company_dir.mkdir(parents=True, exist_ok=True)

    output_file = company_dir / (
        f"{filing['filing_date']}_10-K.html"
    )

    output_file.write_bytes(response.content)

    print(f"Downloaded: {output_file}")
    print(f"File size: {output_file.stat().st_size:,} bytes")


def main():
    ticker = "AAPL"

    print(f"Looking up company: {ticker}")

    cik = get_company_cik(ticker)
    print(f"CIK: {cik}")

    filing = get_latest_10k(cik)
    print(f"Latest 10-K: {filing['filing_date']}")

    download_filing(cik, filing)


if __name__ == "__main__":
    main()