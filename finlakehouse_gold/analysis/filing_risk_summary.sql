SELECT
    ticker,
    filing_date,
    form_type,
    COUNT(*) AS total_risks,
    COUNT(DISTINCT risk_domain) AS risk_domains,
    ROUND(AVG(severity), 2) AS average_severity,
    MAX(severity) AS highest_severity,
    SUM(CASE WHEN severity = 4 THEN 1 ELSE 0 END)
        AS high_severity_risks
FROM finlakehouse.fact_filing_risks
GROUP BY
    ticker,
    filing_date,
    form_type
ORDER BY filing_date DESC;