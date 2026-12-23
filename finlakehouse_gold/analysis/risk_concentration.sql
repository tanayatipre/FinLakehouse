SELECT
    risk_domain,
    COUNT(*) AS total_risks,
    ROUND(
        COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (),
        2
    ) AS risk_percentage,
    SUM(CASE WHEN severity = 4 THEN 1 ELSE 0 END)
        AS high_severity_risks,
    ROUND(
        SUM(CASE WHEN severity = 4 THEN 1 ELSE 0 END) * 100.0
        / COUNT(*),
        2
    ) AS high_severity_percentage
FROM finlakehouse.fact_filing_risks
GROUP BY risk_domain
ORDER BY total_risks DESC;