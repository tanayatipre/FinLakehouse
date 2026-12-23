SELECT
    ticker,
    filing_date,
    risk_domain,
    risk_category,
    severity,
    risk_description,
    evidence_quote
FROM finlakehouse.fact_filing_risks
WHERE severity >= 4
ORDER BY
    severity DESC,
    risk_domain,
    risk_category;