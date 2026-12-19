"""Companion suitability scoring for Aiba vs Okinni (new analysis).

This is NOT the paper's GIS suitability map. It is a transparent,
site-level weighted-sum score built only from:
  * the published AHP weights (Ajayi et al. 2025, Table 4),
  * NASA POWER 2001-2025 climatology at each dam (solar, wind, rainfall),
  * the published microbial means (Tables 1-2) for water quality.

Criteria with no site-level values in the paper (land use/land cover,
soil, elevation, altitude, distance to roads / host communities / river)
are given the same neutral score (0.5) at both dams, so they cannot drive
the comparison; they are listed explicitly so the assumption is visible.
Measured criteria are scored 0-1 by ratio-to-best between the two dams.

Sensitivity analysis: one-at-a-time weight multipliers for the top /
health-relevant criteria, flip thresholds, a rainfall-direction flip, and
a seeded Monte Carlo (Dirichlet) perturbation of all weights.
"""
import csv
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from published_data import CRITERIA, MICROBIAL_MEANS, PUBLISHED_WEIGHTS_PCT

ROOT = Path(__file__).resolve().parent.parent
CLIMATE_CSV = ROOT / "results" / "nasa_power_climatology.csv"
NEUTRAL = 0.5


def annual_climate():
    values = {}
    with open(CLIMATE_CSV) as fh:
        for row in csv.DictReader(fh):
            if row["month"] == "ANN":
                values[(row["site"], row["parameter"])] = float(row["value"])
    return values


def ratio_to_best(aiba, okinni, higher_is_better=True):
    if higher_is_better:
        best = max(aiba, okinni)
        return aiba / best, okinni / best
    best = min(aiba, okinni)
    return best / aiba, best / okinni


def criterion_scores(rainfall_higher_is_better=True):
    """Return {criterion: (aiba_score, okinni_score, basis)}."""
    clim = annual_climate()
    scores = {}
    a, o = ratio_to_best(clim[("Aiba", "ALLSKY_SFC_SW_DWN")],
                         clim[("Okinni", "ALLSKY_SFC_SW_DWN")])
    scores["Solar radiation"] = (a, o, "NASA POWER annual solar irradiance, ratio-to-best")
    a, o = ratio_to_best(clim[("Aiba", "WS2M")], clim[("Okinni", "WS2M")])
    scores["Wind speed"] = (a, o, "NASA POWER annual wind speed at 2 m, ratio-to-best")
    a, o = ratio_to_best(clim[("Aiba", "PRECTOTCORR")],
                         clim[("Okinni", "PRECTOTCORR")],
                         higher_is_better=rainfall_higher_is_better)
    scores["Rainfall"] = (a, o, "NASA POWER annual precipitation, ratio-to-best "
                                f"({'more' if rainfall_higher_is_better else 'less'} "
                                "rain scored better)")
    # Water quality: average of ratio-to-best (lower count is better) over
    # the published microbial indicators.
    per_indicator = {}
    a_parts, o_parts = [], []
    for name, (_unit, aiba_mean, okinni_mean) in MICROBIAL_MEANS.items():
        a_s, o_s = ratio_to_best(aiba_mean, okinni_mean, higher_is_better=False)
        per_indicator[name] = {"aiba_mean": aiba_mean,
                               "okinni_mean": okinni_mean,
                               "aiba_score": round(a_s, 4),
                               "okinni_score": round(o_s, 4)}
        a_parts.append(a_s)
        o_parts.append(o_s)
    scores["Water quality"] = (
        float(np.mean(a_parts)), float(np.mean(o_parts)),
        "Mean ratio-to-best over published coliform, fungi and yeast means "
        "(lower is better)")
    for crit in CRITERIA:
        if crit not in scores:
            scores[crit] = (NEUTRAL, NEUTRAL,
                            "No site-level value in the paper: neutral 0.5 "
                            "at both dams (cannot drive the comparison)")
    return scores, per_indicator, clim


def weighted_scores(weights_pct, scores):
    w = np.array(weights_pct, dtype=float)
    w = w / w.sum()
    aiba = sum(w[k] * scores[c][0] for k, c in enumerate(CRITERIA))
    okinni = sum(w[k] * scores[c][1] for k, c in enumerate(CRITERIA))
    return float(aiba), float(okinni)


def flip_threshold(criterion, scores, lo=0.01, hi=50.0):
    """Weight multiplier for `criterion` at which the ranking flips."""
    k = CRITERIA.index(criterion)

    def diff(mult):
        w = list(PUBLISHED_WEIGHTS_PCT)
        w[k] *= mult
        a, o = weighted_scores(w, scores)
        return o - a

    if diff(lo) * diff(hi) > 0:
        return None
    for _ in range(60):
        mid = (lo + hi) / 2
        if diff(lo) * diff(mid) <= 0:
            hi = mid
        else:
            lo = mid
    return round((lo + hi) / 2, 3)


def main():
    scores, per_indicator, clim = criterion_scores()
    aiba, okinni = weighted_scores(PUBLISHED_WEIGHTS_PCT, scores)

    contributions = []
    w = np.array(PUBLISHED_WEIGHTS_PCT) / sum(PUBLISHED_WEIGHTS_PCT)
    for k, crit in enumerate(CRITERIA):
        contributions.append({
            "criterion": crit,
            "published_weight_pct": PUBLISHED_WEIGHTS_PCT[k],
            "aiba_score": round(scores[crit][0], 4),
            "okinni_score": round(scores[crit][1], 4),
            "aiba_contribution": round(float(w[k] * scores[crit][0]), 4),
            "okinni_contribution": round(float(w[k] * scores[crit][1]), 4),
            "okinni_minus_aiba": round(
                float(w[k] * (scores[crit][1] - scores[crit][0])), 4),
            "basis": scores[crit][2],
        })
    with open(ROOT / "results" / "suitability_scores.csv", "w",
              newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(contributions[0]))
        writer.writeheader()
        writer.writerows(contributions)

    # One-at-a-time sensitivity for the influential / health criteria.
    sensitivity = []
    for crit in ["Solar radiation", "Wind speed", "Water quality", "Rainfall"]:
        k = CRITERIA.index(crit)
        for mult in [0.25, 0.5, 1.0, 1.5, 2.0, 3.0]:
            weights = list(PUBLISHED_WEIGHTS_PCT)
            weights[k] *= mult
            a, o = weighted_scores(weights, scores)
            sensitivity.append({"criterion": crit, "weight_multiplier": mult,
                                "aiba": round(a, 4), "okinni": round(o, 4),
                                "okinni_minus_aiba": round(o - a, 4),
                                "leader": "Okinni" if o > a else "Aiba"})
    with open(ROOT / "results" / "sensitivity_one_at_a_time.csv", "w",
              newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(sensitivity[0]))
        writer.writeheader()
        writer.writerows(sensitivity)

    # Rainfall-direction flip.
    flipped_scores, _, _ = criterion_scores(rainfall_higher_is_better=False)
    fa, fo = weighted_scores(PUBLISHED_WEIGHTS_PCT, flipped_scores)

    # Monte Carlo: Dirichlet perturbation centred on published weights.
    rng = np.random.default_rng(20251219)
    base_w = np.array(PUBLISHED_WEIGHTS_PCT) / sum(PUBLISHED_WEIGHTS_PCT)
    score_vec_a = np.array([scores[c][0] for c in CRITERIA])
    score_vec_o = np.array([scores[c][1] for c in CRITERIA])
    mc_by_concentration = {}
    for concentration in [25, 50, 100]:
        draws = rng.dirichlet(base_w * concentration, size=20000)
        d = draws @ (score_vec_o - score_vec_a)
        mc_by_concentration[str(concentration)] = round(
            100 * float((d > 0).mean()), 1)
        print(f"Dirichlet concentration={concentration}: Okinni ahead in "
              f"{mc_by_concentration[str(concentration)]}% of 20,000 draws")
        if concentration == 50:
            diffs = d

    summary = {
        "base_case": {"aiba": round(aiba, 4), "okinni": round(okinni, 4),
                      "okinni_minus_aiba": round(okinni - aiba, 4),
                      "leader": "Okinni" if okinni > aiba else "Aiba"},
        "annual_climate": {f"{s}|{p}": v for (s, p), v in sorted(clim.items())},
        "water_quality_indicators": per_indicator,
        "rainfall_direction_flip": {"aiba": round(fa, 4),
                                    "okinni": round(fo, 4),
                                    "leader": "Okinni" if fo > fa else "Aiba"},
        "flip_thresholds_weight_multiplier": {
            crit: flip_threshold(crit, scores)
            for crit in ["Solar radiation", "Wind speed", "Water quality",
                         "Rainfall"]},
        "monte_carlo_dirichlet_concentration_50": {
            "draws": 20000, "seed": 20251219,
            "pct_okinni_ahead": round(100 * float((diffs > 0).mean()), 1),
            "diff_median": round(float(np.median(diffs)), 4),
            "diff_p5": round(float(np.percentile(diffs, 5)), 4),
            "diff_p95": round(float(np.percentile(diffs, 95)), 4),
            "pct_okinni_ahead_by_concentration": mc_by_concentration,
        },
        "neutral_criteria": [c for c in CRITERIA
                             if scores[c][0] == NEUTRAL == scores[c][1]],
    }
    (ROOT / "results" / "suitability_summary.json").write_text(
        json.dumps(summary, indent=2))
    print(f"Base case: Aiba={aiba:.4f}  Okinni={okinni:.4f}  "
          f"diff={okinni - aiba:+.4f}")
    print(f"Rainfall flipped: Aiba={fa:.4f}  Okinni={fo:.4f}")
    print("Flip thresholds:", summary["flip_thresholds_weight_multiplier"])
    print("Monte Carlo:", summary["monte_carlo_dirichlet_concentration_50"])
    print("Wrote results/suitability_scores.csv, "
          "results/sensitivity_one_at_a_time.csv, "
          "results/suitability_summary.json")


if __name__ == "__main__":
    main()
