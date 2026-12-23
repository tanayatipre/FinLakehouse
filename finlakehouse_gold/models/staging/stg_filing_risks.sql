
SELECT
    ticker,
    cik,
    CAST(filing_date AS DATE) AS filing_date,
    form_type,
    section,
    risk_category,
    CAST(severity AS INTEGER) AS severity,
    risk_description,
    evidence_quote,
    chunk_id,
    risk_domain,
    risk_domain_reasoning

FROM {{ source('silver', 'fact_filing_risks_iceberg') }}
