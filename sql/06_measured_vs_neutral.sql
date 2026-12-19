-- How much of the model rests on measured site data vs neutral scores?
SELECT
    CASE WHEN cs.basis LIKE 'No site-level%' THEN 'neutral (assumed equal)'
         ELSE 'measured / published' END AS evidence_type,
    COUNT(DISTINCT cs.criterion) AS criteria,
    ROUND(SUM(c.published_weight_pct) / 2.0, 2) AS weight_pct_of_model
FROM criterion_scores cs
JOIN criteria c ON c.criterion = cs.criterion
GROUP BY evidence_type;
