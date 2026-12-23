SELECT
    risk_domain,
    COUNT(*) AS total_risks,
    SUM(CASE WHEN severity = 2 THEN 1 ELSE 0 END) AS severity_2,
    SUM(CASE WHEN severity = 3 THEN 1 ELSE 0 END) AS severity_3,
    SUM(CASE WHEN severity = 4 THEN 1 ELSE 0 END) AS severity_4,
    ROUND(AVG(severity), 2) AS average_severity
FROM finlakehouse.fact_filing_risks
GROUP BY risk_domain
ORDER BY average_severity DESC, total_risks DESC;