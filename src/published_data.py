"""Published values transcribed from Ajayi et al. (2025), Renewable 5(1):41-50.

Source: https://journals.ui.edu.ng/index.php/ren/article/view/2014
(full-text PDF read via the journal site; see data/README.md for provenance).

Only values printed in the paper are stored here. The authors' raw field
data were not available and are not used anywhere in this project.
"""

# --- Study sites (paper, Materials and Methods) ---------------------------
# Aiba: latitude 7 deg 38' to 7 deg 39' N, longitude 4 deg 11' to 4 deg 13' E
#       (Iwo LGA, Osun State). Midpoint used for the climate lookup.
# Okinni: latitude 7 deg 53'32" to 7 deg 53'38" N,
#         longitude 4 deg 32'05" to 4 deg 32'19" E (Egbedore LGA, Osun State;
#         the paper prints the longitude range in reverse order).
#         Midpoint used for the climate lookup.
SITES = {
    "Aiba": {"latitude": 7 + 38.5 / 60, "longitude": 4 + 12 / 60,
             "lga": "Iwo", "state": "Osun"},
    "Okinni": {"latitude": 7 + 53 / 60 + 35 / 3600,
               "longitude": 4 + 32 / 60 + 12 / 3600,
               "lga": "Egbedore", "state": "Osun"},
}

# --- AHP criteria, published weights (paper Table 4) ----------------------
CRITERIA = [
    "Land use / land cover",
    "Soil type",
    "Elevation",
    "Water quality",
    "Altitude",
    "Rainfall",
    "Solar radiation",
    "Wind speed",
    "Distance to roads",
    "Distance to host communities",
    "Distance to river",
]
# Published weights in percent, in CRITERIA order (Table 4). They sum to
# 100.03% as printed (rounding in the paper).
PUBLISHED_WEIGHTS_PCT = [3.80, 3.95, 11.09, 3.85, 7.01, 4.03,
                         20.86, 11.36, 11.36, 11.36, 11.36]
PUBLISHED_CONSISTENCY_RATIO = 0.0575

# Pairwise comparison matrix as printed in Table 4 (rows/columns in
# CRITERIA order, C1..C11 in the paper). Transcribed from the PDF text.
# Note: the solar-radiation vs elevation cell reads 0.65 while the mirrored
# elevation vs solar-radiation cell reads 0.38; 1/0.38 = 2.63, so this one
# pair is not reciprocal as printed/extracted. src/ahp.py tests both the
# matrix as transcribed and a reciprocity-corrected variant.
PAIRWISE_MATRIX = [
    [1.00, 0.76, 0.33, 1.00, 0.58, 1.00, 0.25, 0.33, 0.33, 0.33, 0.33],
    [1.32, 1.00, 0.33, 1.00, 0.58, 1.00, 0.19, 0.33, 0.33, 0.33, 0.33],
    [3.00, 3.00, 1.00, 3.00, 1.73, 3.00, 0.38, 1.00, 1.00, 1.00, 1.00],
    [1.00, 1.00, 0.33, 1.00, 0.58, 1.00, 0.25, 0.33, 0.33, 0.33, 0.33],
    [1.73, 1.73, 0.58, 1.73, 1.00, 1.73, 0.38, 0.58, 0.58, 0.58, 0.58],
    [1.00, 1.00, 0.33, 1.00, 0.58, 1.00, 0.33, 0.33, 0.33, 0.33, 0.33],
    [3.95, 5.20, 0.65, 3.95, 2.87, 3.00, 1.00, 1.63, 1.63, 1.63, 1.63],
    [3.00, 3.00, 1.00, 3.00, 1.73, 3.00, 0.61, 1.00, 1.00, 1.00, 1.00],
    [3.00, 3.00, 1.00, 3.00, 1.73, 3.00, 0.61, 1.00, 1.00, 1.00, 1.00],
    [3.00, 3.00, 1.00, 3.00, 1.73, 3.00, 0.61, 1.00, 1.00, 1.00, 1.00],
    [3.00, 3.00, 1.00, 3.00, 1.73, 3.00, 0.61, 1.00, 1.00, 1.00, 1.00],
]

# --- Published water-quality means (paper Tables 1 and 2) -----------------
# Only the microbial indicators are used for the companion water-quality
# score, because the paper identifies these as the health-relevant
# difference between the dams (coliform significantly higher at Okinni;
# fungal and yeast counts also higher at Okinni). The bacterial-count row
# for Okinni was not legible in the PDF text layer, so bacterial count is
# excluded rather than guessed.
MICROBIAL_MEANS = {
    # indicator: (unit, Aiba mean, Okinni mean)
    "MPA coliform": ("as reported", 10.33, 118.33),
    "Fungi": ("SFU/ml", 32.00, 49.00),
    "Yeast": ("SFU/ml", 25.33, 28.67),
}
