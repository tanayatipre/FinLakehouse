SELECT
    severity,
    COUNT(*) AS total_risks,
    ROUND(
        COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (),
        2
    ) AS percentage
FROM finlakehouse.fact_filing_risks
GROUP BY severity
ORDER BY severity;