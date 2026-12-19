-- Weighted-sum suitability score per dam (published weights normalised).
SELECT
    cs.site,
    ROUND(SUM(c.published_weight_pct * cs.score)
          / (SELECT SUM(published_weight_pct) FROM criteria), 4)
        AS suitability_score
FROM criterion_scores cs
JOIN criteria c ON c.criterion = cs.criterion
GROUP BY cs.site
ORDER BY suitability_score DESC;
