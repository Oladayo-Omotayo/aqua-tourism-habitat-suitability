# Data provenance

## 1. Published values (Ajayi et al. 2025)

Ajayi, F. J., Ogunjimi, A. A., Akande, S. O., Olaniyi, O. E., Odewunmi,
O. S. & Omotayo, O. E. (2025). Eco-hydrological characteristics and habitat
suitability model for aqua tourism development in Aiba and Okinni dams.
*Renewable*, 5(1), 41–50.
https://journals.ui.edu.ng/index.php/ren/article/view/2014

The article landing page (abstract, authors, keywords) and the full-text
PDF were read from the journal website. Values transcribed into
`src/published_data.py`:

- Dam coordinate ranges and locations (Materials and Methods). Midpoints
  used for climate lookup: Aiba 7.6417°N, 4.2000°E (published range
  7°38′–7°39′N, 4°11′–4°13′E, Iwo LGA); Okinni 7.8931°N, 4.5367°E
  (published range 7°53′32″–7°53′38″N, 4°32′05″–4°32′19″E, Egbedore LGA;
  the paper prints the longitude range in reverse order). Coordinate
  uncertainty is therefore roughly ±1–2 km for Aiba and a few hundred
  metres for Okinni — immaterial for the coarse climate grids below, but
  these points should not be used for site engineering.
- AHP criteria, pairwise comparison matrix, weights and consistency ratio
  0.0575 (Table 4). One cell pair is non-reciprocal as printed/extracted
  (elevation-vs-solar 0.38 vs solar-vs-elevation 0.65); see README.
- Microbial means (Tables 1–2): MPA coliform Aiba 10.33, Okinni 118.33;
  fungi 32.00 vs 49.00 SFU/ml; yeast 25.33 vs 28.67 SFU/ml. The Okinni
  bacterial-count value was not legible in the PDF text layer and is
  excluded rather than guessed.

The authors' raw field data and GIS layers were **not** available and are
not used. No unpublished data of any kind is included in this repository.

## 2. NASA POWER climatology (new, open data)

- Service: NASA POWER (Prediction Of Worldwide Energy Resources)
  climatology API, https://power.larc.nasa.gov/ — free, no API key.
- Request: `GET /api/temporal/climatology/point` with
  `parameters=ALLSKY_SFC_SW_DWN,WS2M,PRECTOTCORR,T2M&community=RE` at each
  dam midpoint (exact URLs and retrieval timestamp in
  `results/nasa_power_metadata.json`).
- Coverage: 2001–2025 monthly and annual climatologies (API header:
  "25-year Meteorological and Solar Monthly & Annual Climatologies
  (January 2001 - December 2025)"; sources MERRA-2, SYN1DEG, POWER).
- Units: solar kWh/m²/day; wind m/s at 2 m; precipitation mm/day;
  temperature °C at 2 m.
- Cached derived values: `results/nasa_power_climatology.csv` (104 rows:
  2 sites × 4 parameters × 13 month/annual values). This is the complete
  retrieved dataset — it is small, so it is committed; re-running
  `python src/download_climate.py` refreshes it. If the API is
  unreachable, the script falls back to the cache and prints a warning;
  it never substitutes invented values.
- Resolution caveat: the solar source is a 1° grid, so both dams return
  identical solar series; wind/rainfall/temperature are MERRA-2
  reanalysis grid values, not dam-level measurements.

## 3. Derived data

`results/suitability_scores.csv`, `results/ahp_weights_comparison.csv`,
`results/sensitivity_one_at_a_time.csv`, `results/sql_*.csv` and the JSON
summaries are all produced by `python src/run_all.py` from the two
sources above. Nothing in `results/` is hand-entered.
