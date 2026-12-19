"""Analytic Hierarchy Process (AHP) reproduction from the published matrix.

Computes criterion weights three standard ways (principal eigenvector,
row geometric mean, column-normalised row average), the consistency index
and consistency ratio (Saaty random index RI = 1.51 for n = 11), and
compares everything with the weights and CR printed in Ajayi et al. (2025)
Table 4. Also runs a reciprocity-corrected variant of the one
non-reciprocal cell (solar radiation vs elevation).
"""
import csv
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from published_data import (CRITERIA, PAIRWISE_MATRIX,
                            PUBLISHED_CONSISTENCY_RATIO,
                            PUBLISHED_WEIGHTS_PCT)

ROOT = Path(__file__).resolve().parent.parent
RI = {1: 0.0, 2: 0.0, 3: 0.58, 4: 0.90, 5: 1.12, 6: 1.24, 7: 1.32,
      8: 1.41, 9: 1.45, 10: 1.49, 11: 1.51, 12: 1.48}


def eigenvector_weights(m):
    values, vectors = np.linalg.eig(m)
    i = int(np.argmax(values.real))
    w = np.abs(vectors[:, i].real)
    return w / w.sum(), float(values[i].real)


def geometric_mean_weights(m):
    w = np.exp(np.log(m).mean(axis=1))
    return w / w.sum()


def column_normalised_weights(m):
    return (m / m.sum(axis=0)).mean(axis=1)


def consistency(m, w):
    n = len(w)
    lambda_max = float((m @ w / w).mean())
    ci = (lambda_max - n) / (n - 1)
    return lambda_max, ci, ci / RI[n]


def analyse(matrix, label):
    m = np.array(matrix, dtype=float)
    w_eig, _ = eigenvector_weights(m)
    out = {"label": label}
    for name, w in [("eigenvector", w_eig),
                    ("geometric_mean", geometric_mean_weights(m)),
                    ("column_normalised", column_normalised_weights(m))]:
        lam, ci, cr = consistency(m, w)
        out[name] = {
            "weights_pct": [round(float(x * 100), 3) for x in w],
            "lambda_max": round(lam, 4),
            "consistency_index": round(ci, 4),
            "consistency_ratio": round(cr, 4),
            "mean_abs_diff_vs_published_pp": round(
                float(np.abs(w * 100 - PUBLISHED_WEIGHTS_PCT).mean()), 3),
            "max_abs_diff_vs_published_pp": round(
                float(np.abs(w * 100 - PUBLISHED_WEIGHTS_PCT).max()), 3),
        }
    # Reciprocity audit: a_ij * a_ji should equal 1.
    dev = np.abs(m * m.T - 1.0)
    i, j = np.unravel_index(int(np.argmax(dev)), dev.shape)
    out["reciprocity"] = {
        "max_abs_deviation": round(float(dev.max()), 3),
        "worst_pair": [CRITERIA[i], CRITERIA[j]],
        "values": [float(m[i, j]), float(m[j, i])],
    }
    return out


def main():
    results = {"published_weights_pct": PUBLISHED_WEIGHTS_PCT,
               "published_weight_sum_pct": round(sum(PUBLISHED_WEIGHTS_PCT), 2),
               "published_consistency_ratio": PUBLISHED_CONSISTENCY_RATIO,
               "criteria": CRITERIA}
    results["as_transcribed"] = analyse(PAIRWISE_MATRIX, "as transcribed")

    corrected = [row[:] for row in PAIRWISE_MATRIX]
    solar, elev = CRITERIA.index("Solar radiation"), CRITERIA.index("Elevation")
    corrected[solar][elev] = round(1.0 / PAIRWISE_MATRIX[elev][solar], 2)
    results["reciprocity_corrected"] = analyse(
        corrected, f"solar-vs-elevation set to {corrected[solar][elev]} "
                   f"(= 1/0.38)")

    out_json = ROOT / "results" / "ahp_reproduction.json"
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(results, indent=2))

    rows = []
    for k, crit in enumerate(CRITERIA):
        rows.append({
            "criterion": crit,
            "published_pct": PUBLISHED_WEIGHTS_PCT[k],
            "eigenvector_pct": results["as_transcribed"]["eigenvector"]["weights_pct"][k],
            "geometric_mean_pct": results["as_transcribed"]["geometric_mean"]["weights_pct"][k],
            "column_normalised_pct": results["as_transcribed"]["column_normalised"]["weights_pct"][k],
            "eigenvector_corrected_pct": results["reciprocity_corrected"]["eigenvector"]["weights_pct"][k],
        })
    with open(ROOT / "results" / "ahp_weights_comparison.csv", "w",
              newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    for key in ["as_transcribed", "reciprocity_corrected"]:
        e = results[key]["eigenvector"]
        print(f"{key}: eigenvector weights (%) = {e['weights_pct']}")
        print(f"  lambda_max={e['lambda_max']}  CI={e['consistency_index']}  "
              f"CR={e['consistency_ratio']}  (published CR="
              f"{PUBLISHED_CONSISTENCY_RATIO})")
        print(f"  mean |diff| vs published = "
              f"{e['mean_abs_diff_vs_published_pp']} pp, max = "
              f"{e['max_abs_diff_vs_published_pp']} pp")
    print("Reciprocity:", results["as_transcribed"]["reciprocity"])
    print(f"Wrote {out_json} and results/ahp_weights_comparison.csv")


if __name__ == "__main__":
    main()
