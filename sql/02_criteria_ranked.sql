-- Published AHP criteria ranked by weight, with cumulative share.
SELECT
    criterion,
    published_weight_pct,
    ROUND(100.0 * published_weight_pct
          / (SELECT SUM(published_weight_pct) FROM criteria), 2)
        AS normalised_weight_pct,
    ROUND(SUM(published_weight_pct) OVER (
              ORDER BY published_weight_pct DESC, criterion)
          / (SELECT SUM(published_weight_pct) FROM criteria) * 100, 1)
        AS cumulative_share_pct
FROM criteria
ORDER BY published_weight_pct DESC, criterion;
