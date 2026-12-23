SELECT
    risk_domain,
    COUNT(*) AS total_risks,
    ROUND(
        COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (),
        2
    ) AS percentage,
    ROUND(AVG(severity), 2) AS average_severity,
    MAX(severity) AS highest_severity
FROM finlakehouse.fact_filing_risks
GROUP BY risk_domain
ORDER BY total_risks DESC;