# Which dam is better for aqua tourism — Aiba or Okinni?

**Author:** Oladayo Omotayo — MSc Data Science, University of Aberdeen; previously an ecology and biodiversity-conservation researcher in Nigeria.

> **Based on my co-authored paper:** Ajayi, F. J., Ogunjimi, A. A., Akande, S. O., Olaniyi, O. E., Odewunmi, O. S. & **Omotayo, O. E.** (2025). Eco-hydrological characteristics and habitat suitability model for aqua tourism development in Aiba and Okinni dams. *Renewable*, 5(1), 41–50. https://journals.ui.edu.ng/index.php/ren/article/view/2014
>
> This repository is a **companion analysis**, not the paper itself. It reproduces the paper's Analytic Hierarchy Process (AHP) weighting from the published pairwise-comparison matrix, then adds new analysis the paper did not do: real climate data for both dams from NASA, a transparent site-level suitability score, and sensitivity analysis. **I do not have access to the authors' raw field data** — everything here is built from values printed in the paper plus open climate data, and each number below is labelled as *published* or *new*.

## In plain English

**The problem.** Aiba Dam (near Iwo) and Okinni Dam (near Okinni, Egbedore) in Osun State, Nigeria, could both host water-based tourism — boating, swimming, fishing, picnics — bringing income to nearby communities. But building tourism on a polluted or poorly suited wetland wastes money and can harm visitors and wildlife. Decision-makers need to know what makes a dam suitable, and how the two dams compare.

**What the paper did.** Our team sampled water at three points on each dam, mapped the wetlands with GPS and Landsat satellite imagery, and interviewed 20 tourism and wetland experts. The experts compared 11 suitability factors against each other (the AHP method), and those comparisons were combined with GIS mapping. The headline findings: **solar radiation was the single most important factor (20.86% of the decision)**, followed by wind speed, distance to roads, distance to host communities and distance to river (11.36% each). Water quality was the worrying part: coliform bacteria — a pollution indicator — were about **11 times higher at Okinni** (mean 118.33 vs 10.33 at Aiba; the only statistically significant physicochemical difference), and fungal and yeast counts were also higher at Okinni.

**What I did in this project, step by step:**

1. Took the paper's published factor weights and its 11×11 expert comparison matrix (Table 4 of the paper).
2. Rebuilt the AHP maths from scratch in Python to check the published weights and consistency ratio.
3. Downloaded real 2001–2025 climate data (sunshine, wind, rainfall) for both dam locations from NASA's free POWER service.
4. Scored each dam 0–1 on the factors where real site data exist, using the published weights; factors with no published site values were held equal at both dams so they cannot distort the comparison.
5. Stress-tested the result: changed the big weights, flipped assumptions, and ran 20,000 Monte Carlo weight combinations to see whether the ranking survives.
6. Cross-checked every headline number with SQL queries over the same data.

![Workflow diagram](figures/00_workflow.svg)

**What I found.**

- **The paper's ranking reproduces.** Recomputing the AHP from the published matrix puts solar radiation first and the same four factors tied second, exactly as published — although the recomputed weights differ slightly from the printed ones (solar 17.2% recomputed vs 20.86% printed; see Technical detail for why, including one non-reciprocal cell in the printed matrix). The *order* of what matters is robust; the exact percentages should be treated as approximate.
- **The two dams get identical sunshine** in NASA's data (4.58 kWh/m²/day annual average at both) — they fall in the same coarse satellite grid cell for solar data, so the paper's most important factor cannot separate them at this resolution. Sunshine peaks in November (5.07) and dips in August (3.53), the cloudy heart of the rainy season.
- **Okinni is windier and drier; Aiba is wetter with cleaner water.** Annual wind speed: 1.71 m/s at Okinni vs 0.99 m/s at Aiba. Rainfall: 4.1 vs 4.7 mm/day. But Aiba wins clearly on water quality because of Okinni's coliform, fungi and yeast counts.
- **Overall companion score: Okinni 0.678, Aiba 0.653** (out of 1) — Okinni edges ahead, driven almost entirely by its wind advantage (+0.048 of the gap), partly offset by water quality (−0.018) and rainfall (−0.005).
- **But that lead is fragile, and this is the most important finding.** If water quality were weighted about **2.4× more** than the experts weighted it — a reasonable stance if visitor health is the priority — Aiba takes the lead. If wind mattered about half as much, Aiba also leads. Across 20,000 randomly perturbed weight sets, Okinni leads in 87% — likely ahead on the experts' values, but far from certain, and the answer flips under a health-first weighting.

**What this means for a real decision.** Neither dam is a write-off: both have strong sunshine, the factor experts valued most. Okinni's edge rests on wind (relevant to sailing and comfort) measured on a coarse climate grid, while its weakness — microbial pollution — is measured directly in the water and is a health risk for swimming. A sensible investment sequence is: (1) treat Okinni's water-quality problem first (waste management around the dam, as the paper recommends) before promoting water-contact tourism there; (2) Aiba, with cleaner water, is the safer first site for swimming-type activities; (3) before committing capital, measure the factors this analysis had to hold neutral — road access, distance to host communities, land cover — because together they carry about 60% of the decision weight and could easily overturn a 0.025-point gap.

---

## Technical detail

### Reproduced from the paper vs new companion analysis

| Component | Source |
|---|---|
| 11 criteria, published weights, consistency ratio 0.0575 | **Published** (Table 4) |
| Pairwise comparison matrix | **Published** (Table 4), transcribed in `src/published_data.py` |
| Coliform / fungi / yeast means per dam | **Published** (Tables 1–2) |
| Dam coordinates | **Published** ranges; midpoints used (see Limitations) |
| AHP recomputation (eigenvector, geometric mean, column-normalised; CR; reciprocity audit) | **New** |
| NASA POWER 2001–2025 climatology at both dams | **New** (open data) |
| Site-level weighted-sum suitability scores | **New** |
| Sensitivity / Monte Carlo rank-stability analysis | **New** |
| SQL cross-checks | **New** |

The paper's GIS suitability *maps* are **not** reproduced: they require the authors' spatial layers, which are not published. This project scores each dam as a whole site, not pixel by pixel.

### Headline results (from the actual run; see `results/`)

| | |
|---|---|
| Published top criterion | Solar radiation, 20.86% |
| Published tied-second criteria | Wind speed, distance to roads, distance to host communities, distance to river — 11.36% each |
| Published least-weighted | Land use/land cover 3.80%, water quality 3.85%, soil 3.95% |
| Published consistency ratio | 0.0575 (< 0.10 threshold) |
| Recomputed eigenvector weight, solar | 17.23% (matrix as transcribed); 18.93% (reciprocity-corrected) |
| Recomputed CR | −0.0049 as transcribed (λmax = 10.926 < n, a symptom of the non-reciprocal cell); 0.0026 corrected — both far below the printed 0.0575 |
| Mean absolute difference, recomputed vs published weights | 0.66 pp as transcribed; 0.38 pp corrected |
| NASA POWER annual solar (both dams) | 4.5845 kWh/m²/day |
| NASA POWER annual wind | Aiba 0.99 m/s; Okinni 1.71 m/s |
| NASA POWER annual rainfall | Aiba 4.70 mm/day; Okinni 4.10 mm/day |
| Companion suitability score | **Okinni 0.6776; Aiba 0.6526** (gap +0.0250) |
| Ranking flip thresholds | Water-quality weight ×2.42, or wind weight ×0.48, puts Aiba ahead; solar weight alone never flips it |
| Monte Carlo (Dirichlet, concentration 50, 20,000 draws) | Okinni ahead in 87.0% of draws; median gap +0.024, 5th–95th percentile −0.012 to +0.065 |

![Published AHP weights](figures/01_published_weights.svg)

The top five criteria carry 66.3% of the total weight (SQL query `02_criteria_ranked.sql`): sunshine and accessibility/community proximity dominate the experts' judgement, while water quality — the factor with the clearest measured difference between the dams — carries only 3.85%. That tension is exactly what the sensitivity analysis explores.

### AHP reproduction

Weights were recomputed three standard ways from the transcribed 11×11 matrix: principal eigenvector, row geometric mean, and column-normalised row average (`src/ahp.py`). All three agree closely with each other and reproduce the published ranking (solar first; wind/roads/host communities/river tied next; elevation 11.09% published vs 11.62% recomputed; land use/land cover last). They do not reproduce the printed percentages exactly, and the recomputed consistency ratio (≈0.003 after correction) is much lower than the printed 0.0575.

One concrete cause is visible in the printed matrix: the elevation-vs-solar cell reads 0.38 while the mirrored solar-vs-elevation cell reads 0.65, and 1/0.38 = 2.63 ≠ 0.65 — the only strongly non-reciprocal pair (max |aᵢⱼ·aⱼᵢ − 1| = 0.753; every other pair is reciprocal to rounding). This may be a typesetting or text-extraction artefact (2.65 misread as 0.65 would fit the reciprocal). Setting that cell to 2.63 moves the recomputed weights closer to published (mean absolute difference 0.38 pp, solar 18.93%) but still not exact, so the printed weights/CR were probably produced from unrounded expert judgements or GIS software defaults that cannot be recovered from the rounded table. The honest conclusion: **use the published ranking with confidence, the exact percentages with caution** — and note the companion scoring below uses the *published* weights, so it stays faithful to the paper.

![AHP reproduction](figures/02_ahp_reproduction.svg)

### Climate data (new)

NASA POWER climatology API (no key required), 2001–2025 monthly and annual climatologies, at the midpoint of each dam's published coordinate range — Aiba (7.6417°N, 4.2000°E), Okinni (7.8931°N, 4.5367°E). Parameters: `ALLSKY_SFC_SW_DWN` (solar), `WS2M` (wind at 2 m), `PRECTOTCORR` (rainfall), `T2M` (temperature, context: 24.95 °C Aiba, 24.98 °C Okinni annual mean). Retrieved values are cached in `results/nasa_power_climatology.csv` with request metadata in `results/nasa_power_metadata.json`; see `data/README.md` for provenance.

![NASA POWER climatology](figures/03_nasa_power_climatology.svg)

Seasonality is shared: solar peaks in November and troughs in August at both dams; rainfall peaks in September (10.58 mm/day Aiba, 9.60 Okinni) and is lowest in December (0.62 / 0.41). For tourism planning this suggests the sunniest, driest window is roughly November–February. The identical solar series at both dams is a resolution artefact — NASA's solar source (SYN1DEG) is a 1° grid, and both dams fall in the same cell — while wind and rainfall come from the finer MERRA-2 reanalysis and do differ. The wind difference (1.71 vs 0.99 m/s) should therefore be read as a grid-cell difference, not a measurement at the dam wall.

### Companion suitability scoring (new)

Weighted sum with published weights (normalised; they sum to 100.03% as printed). Measured criteria are scored 0–1 by ratio-to-best between the two dams:

- **Solar radiation** (20.86%): 1.000 vs 1.000 — identical NASA values.
- **Wind speed** (11.36%): Aiba 0.579, Okinni 1.000.
- **Rainfall** (4.03%): Aiba 1.000, Okinni 0.872 (base case scores more rain as better for water availability; flipping this is tested below).
- **Water quality** (3.85%): Aiba 1.000, Okinni 0.541 — the mean ratio-to-best over the published coliform (10.33 vs 118.33), fungi (32.00 vs 49.00 SFU/ml) and yeast (25.33 vs 28.67 SFU/ml) means, lower being better. The bacterial-count row for Okinni was not legible in the PDF text layer, so it is excluded rather than guessed.
- **Seven criteria with no published site values** (land use/land cover, soil, elevation, altitude, distance to roads / host communities / river; 59.93% of total weight): neutral 0.5 at both dams. They lift both scores equally and cannot affect the ranking — the SQL check `06_measured_vs_neutral.sql` quantifies this split (40.10% measured vs 59.93% neutral).

![Suitability comparison](figures/04_suitability_comparison.svg)

### Sensitivity analysis (new)

One-at-a-time weight multipliers (renormalised after scaling), flip thresholds by bisection, a rainfall-direction flip, and Dirichlet Monte Carlo perturbation of all 11 weights (`src/suitability.py`, seed fixed):

- **Water quality ×2.42** (≈9.3% effective weight) flips the lead to Aiba; at ×3 the gap is clearly negative. A health-first decision-maker plausibly weights water quality this much — the experts' 3.85% is arguably the model's most contestable judgement given Okinni's coliform counts.
- **Wind ×0.48** flips it to Aiba: the entire Okinni lead depends on one coarse-grid climate variable keeping its full expert weight.
- **Solar weight never flips the ranking** (identical scores), and rainfall would need ×5.87; flipping the rainfall direction (less rain = better visitor comfort) widens Okinni's lead to 0.683 vs 0.648.
- Monte Carlo: Okinni ahead in 79.9% / 87.0% / 94.0% of draws at Dirichlet concentrations 25 / 50 / 100 (smaller concentration = larger perturbations).

![Sensitivity](figures/05_sensitivity.svg)

### SQL component

`sql/` contains the schema and five queries (ranked criteria with cumulative share; weighted suitability per dam; gap contributions; annual climate; measured-vs-neutral weight split), executed against SQLite by `src/sql_analysis.py`. Outputs are saved as `results/sql_*.csv` and `results/sql_outputs.txt`. The SQL weighted scores match the Python scores exactly (Okinni 0.6776, Aiba 0.6526), cross-validating the implementation.

## How to run

```bash
git clone <this-repo>
cd aqua-tourism-habitat-suitability
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python src/run_all.py        # climate download (cached) -> AHP -> scoring -> SQL -> figures
python tests/test_ahp.py
```

The climate step calls the NASA POWER API; if it is unreachable it falls back to the cached CSV in `results/` and says so. All figures are SVG.

## Repository structure

```
src/published_data.py    values transcribed from the paper (with sources)
src/download_climate.py  NASA POWER climatology download + cache
src/ahp.py               AHP reproduction, consistency, reciprocity audit
src/suitability.py       companion scoring + sensitivity + Monte Carlo
src/sql_analysis.py      builds SQLite DB, runs sql/*.sql, saves outputs
src/make_figures.py      all SVG figures
src/run_all.py           end-to-end pipeline
sql/                     schema + 5 analysis queries
results/                 CSV/JSON/TXT outputs, cached climate values
figures/                 SVG figures embedded above
data/README.md           data provenance and download notes
tests/test_ahp.py        unit tests (no network)
```

## Limitations

- **No raw data, no GIS layers.** The paper's suitability maps and site measurements beyond the printed tables were not available; seven of eleven criteria (59.93% of weight) are held neutral, so the companion score compares the dams only on climate and microbial water quality. Real road/community/land-cover data could change the ranking.
- **Printed AHP table is rounded and partly inconsistent** (one non-reciprocal cell; weights/CR not exactly reproducible). Rankings are robust; exact percentages are approximate.
- **Coarse climate grids.** Solar data are identical for both dams (1° grid); wind/rainfall differences are reanalysis grid-cell differences, not dam-level measurements. Coordinates are midpoints of the paper's published ranges (Aiba's range spans about 1′ of latitude and 2′ of longitude), adequate for climatology lookup but not for site engineering.
- **Ratio-to-best scoring with two sites** is relative, not absolute: a score of 1.0 means "better of these two", not "meets a recreational-water standard". On published counts, Okinni's microbial levels may fail such standards regardless of its relative score — the paper itself calls for water-quality improvement before tourism development.
- **Water-quality score** averages three microbial indicators equally and excludes bacterial count (illegible in the PDF text) and all physicochemical parameters, following the paper's finding that only coliform differed significantly.
- **Rainfall direction is a judgement call** (water availability vs visitor comfort); both directions are reported.
- Expert weights come from 20 stakeholders in one study; the Monte Carlo analysis shows how much the conclusion depends on them.

## Skills demonstrated

Reproducible research from a published paper · AHP / multi-criteria decision analysis with consistency checking · open-API climate data (NASA POWER) with caching and provenance · sensitivity and Monte Carlo rank-stability analysis · SQL (SQLite, window functions) cross-validation · plain-English science communication.

## Author

**Oladayo Omotayo** — MSc Data Science, University of Aberdeen. Background in ecology and biodiversity conservation research in Nigeria; building a data-science portfolio across ecology, business, finance and tech. Co-author of Ajayi et al. (2025), the paper this project accompanies.
