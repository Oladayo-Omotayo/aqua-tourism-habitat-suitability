-- Which criteria drive the Okinni-minus-Aiba gap, largest first.
SELECT
    c.criterion,
    c.published_weight_pct,
    a.score AS aiba_score,
    o.score AS okinni_score,
    ROUND(c.published_weight_pct * (o.score - a.score)
          / (SELECT SUM(published_weight_pct) FROM criteria), 4)
        AS contribution_to_gap
FROM criteria c
JOIN criterion_scores a
  ON a.criterion = c.criterion AND a.site = 'Aiba'
JOIN criterion_scores o
  ON o.criterion = c.criterion AND o.site = 'Okinni'
ORDER BY ABS(contribution_to_gap) DESC;
