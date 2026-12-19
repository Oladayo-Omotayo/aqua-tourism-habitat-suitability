-- NASA POWER annual climatology at each dam (2001-2025).
SELECT site, parameter, value
FROM climate
WHERE month = 'ANN'
ORDER BY parameter, site;
