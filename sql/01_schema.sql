-- Schema for the aqua-tourism suitability companion analysis.
-- Populated by src/sql_analysis.py from published weights (Ajayi et al.
-- 2025, Table 4), companion criterion scores and NASA POWER climatology.
CREATE TABLE sites (
    site      TEXT PRIMARY KEY,
    lga       TEXT,
    latitude  REAL,
    longitude REAL
);
CREATE TABLE criteria (
    criterion           TEXT PRIMARY KEY,
    published_weight_pct REAL
);
CREATE TABLE criterion_scores (
    site      TEXT REFERENCES sites(site),
    criterion TEXT REFERENCES criteria(criterion),
    score     REAL,   -- 0-1, ratio-to-best or neutral 0.5 (see basis)
    basis     TEXT,
    PRIMARY KEY (site, criterion)
);
CREATE TABLE climate (
    site      TEXT REFERENCES sites(site),
    parameter TEXT,   -- NASA POWER parameter code
    month     TEXT,   -- JAN..DEC, ANN
    value     REAL
);
