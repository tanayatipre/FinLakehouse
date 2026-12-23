SELECT
    COUNT(*) AS total_rows,

    COUNT(DISTINCT chunk_id || '|' || risk_category || '|' ||
          evidence_quote) AS unique_risks,

    SUM(CASE WHEN ticker IS NULL THEN 1 ELSE 0 END)
        AS missing_ticker,

    SUM(CASE WHEN filing_date IS NULL THEN 1 ELSE 0 END)
        AS missing_filing_date,

    SUM(CASE WHEN risk_domain IS NULL THEN 1 ELSE 0 END)
        AS missing_risk_domain,

    SUM(CASE WHEN severity IS NULL THEN 1 ELSE 0 END)
        AS missing_severity,

    SUM(CASE WHEN evidence_quote IS NULL OR TRIM(evidence_quote) = ''
        THEN 1 ELSE 0 END) AS missing_evidence

FROM finlakehouse.fact_filing_risks;