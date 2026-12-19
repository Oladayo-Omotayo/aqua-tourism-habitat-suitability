"""Generate all figures as SVG from the executed results in results/."""
import csv
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

ROOT = Path(__file__).resolve().parent.parent
FIG = ROOT / "figures"
GREEN, SAND, TEAL, RUST = "#2e7d5b", "#fdf1e3", "#1d6f77", "#c05621"
plt.rcParams.update({"font.size": 10, "axes.spines.top": False,
                     "axes.spines.right": False})


def save(fig, name):
    FIG.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIG / name, format="svg", bbox_inches="tight")
    plt.close(fig)
    print("Wrote figures/" + name)


def read_csv(name):
    with open(ROOT / "results" / name) as fh:
        return list(csv.DictReader(fh))


def workflow():
    steps = [
        ("1. Read the\npaper", "Ajayi et al. (2025):\n11 criteria, AHP\nweights, water-\nquality means"),
        ("2. Rebuild\nthe AHP", "Eigenvector weights\n+ consistency ratio\nfrom the published\npairwise matrix"),
        ("3. Add real\nclimate data", "NASA POWER solar,\nwind and rainfall\nclimatology at\nboth dams"),
        ("4. Score\nboth dams", "Weighted sum using\npublished weights;\nunmeasured criteria\nheld neutral"),
        ("5. Stress-\ntest it", "Vary the big weights,\nflip assumptions,\nMonte Carlo:\ndoes the ranking hold?"),
        ("6. Decide\nwhat it means", "Where investment\nand water-quality\nwork matter most"),
    ]
    fig, ax = plt.subplots(figsize=(11, 2.6))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 3)
    ax.axis("off")
    for i, (title, body) in enumerate(steps):
        x = 0.15 + i * 1.98
        ax.add_patch(FancyBboxPatch(
            (x, 0.55), 1.72, 1.95,
            boxstyle="round,pad=0.06,rounding_size=0.12",
            facecolor="#e8f3ec" if i % 2 == 0 else SAND,
            edgecolor=GREEN, linewidth=1.2))
        ax.text(x + 0.86, 2.18, title, ha="center", va="center",
                fontsize=9.5, fontweight="bold", color="#1d4d38")
        ax.text(x + 0.86, 1.18, body, ha="center", va="center", fontsize=8)
        if i < len(steps) - 1:
            ax.add_patch(FancyArrowPatch((x + 1.78, 1.52), (x + 1.98, 1.52),
                                         arrowstyle="->", mutation_scale=14,
                                         color=GREEN, linewidth=1.6))
    save(fig, "00_workflow.svg")


def weights_chart():
    rows = read_csv("ahp_weights_comparison.csv")
    rows.sort(key=lambda r: float(r["published_pct"]))
    fig, ax = plt.subplots(figsize=(8.5, 5))
    vals = [float(r["published_pct"]) for r in rows]
    colours = [RUST if r["criterion"] == "Solar radiation" else GREEN
               for r in rows]
    ax.barh([r["criterion"] for r in rows], vals, color=colours)
    for i, v in enumerate(vals):
        ax.text(v + 0.3, i, f"{v:.2f}%", va="center", fontsize=9)
    ax.set_xlabel("Published AHP weight (%) — Ajayi et al. (2025), Table 4")
    ax.set_title("What matters most for aqua-tourism suitability?")
    ax.set_xlim(0, max(vals) * 1.18)
    save(fig, "01_published_weights.svg")


def ahp_comparison():
    rows = read_csv("ahp_weights_comparison.csv")
    rows.sort(key=lambda r: -float(r["published_pct"]))
    labels = [r["criterion"] for r in rows]
    x = range(len(rows))
    fig, ax = plt.subplots(figsize=(10, 4.8))
    ax.bar([i - 0.2 for i in x], [float(r["published_pct"]) for r in rows],
           width=0.4, label="Published (Table 4)", color=GREEN)
    ax.bar([i + 0.2 for i in x], [float(r["eigenvector_pct"]) for r in rows],
           width=0.4, label="Recomputed eigenvector (matrix as transcribed)",
           color=RUST)
    ax.set_xticks(list(x))
    ax.set_xticklabels(labels, rotation=35, ha="right", fontsize=8.5)
    ax.set_ylabel("Weight (%)")
    ax.set_title("AHP reproduction: published vs recomputed weights")
    ax.legend(frameon=False, fontsize=9)
    save(fig, "02_ahp_reproduction.svg")


def climate_monthly():
    rows = read_csv("nasa_power_climatology.csv")
    months = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN",
              "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
    panels = [("ALLSKY_SFC_SW_DWN", "Solar irradiance (kWh/m$^2$/day)"),
              ("WS2M", "Wind speed at 2 m (m/s)"),
              ("PRECTOTCORR", "Precipitation (mm/day)")]
    fig, axes = plt.subplots(1, 3, figsize=(11, 3.6), sharex=True)
    for ax, (param, title) in zip(axes, panels):
        for site, colour in [("Aiba", GREEN), ("Okinni", RUST)]:
            vals = [float(next(r["value"] for r in rows
                               if r["site"] == site
                               and r["parameter"] == param
                               and r["month"] == m)) for m in months]
            ax.plot(months, vals, marker="o", ms=3, label=site, color=colour)
        ax.set_title(title, fontsize=10)
        ax.tick_params(axis="x", rotation=45, labelsize=8)
    axes[0].legend(frameon=False)
    fig.suptitle("NASA POWER 2001-2025 monthly climatology at the two dams",
                 y=1.02)
    save(fig, "03_nasa_power_climatology.svg")


def suitability_chart():
    rows = read_csv("suitability_scores.csv")
    summary = json.loads((ROOT / "results" /
                          "suitability_summary.json").read_text())
    measured = [r for r in rows if not r["basis"].startswith("No site-level")]
    neutral_weight = sum(float(r["published_weight_pct"]) for r in rows
                         if r["basis"].startswith("No site-level"))
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4.2),
                                   gridspec_kw={"width_ratios": [1, 1.6]})
    sites = ["Aiba", "Okinni"]
    totals = [summary["base_case"]["aiba"], summary["base_case"]["okinni"]]
    ax1.bar(sites, totals, color=[GREEN, RUST])
    for i, v in enumerate(totals):
        ax1.text(i, v + 0.015, f"{v:.3f}", ha="center", fontweight="bold")
    ax1.set_ylim(0, 1)
    ax1.set_ylabel("Weighted suitability score (0-1)")
    ax1.set_title("Overall companion score")
    # Gap contributions for measured criteria only.
    measured.sort(key=lambda r: float(r["okinni_minus_aiba"]))
    gaps = [float(r["okinni_minus_aiba"]) for r in measured]
    ax2.barh([r["criterion"] for r in measured], gaps,
             color=[RUST if g > 0 else GREEN for g in gaps])
    ax2.axvline(0, color="black", linewidth=0.8)
    ax2.set_xlabel("Contribution to Okinni - Aiba gap")
    ax2.set_title(f"What drives the gap? (neutral criteria: "
                  f"{neutral_weight:.1f}% of weight, equal at both dams)")
    save(fig, "04_suitability_comparison.svg")


def sensitivity_chart():
    rows = read_csv("sensitivity_one_at_a_time.csv")
    fig, ax = plt.subplots(figsize=(8.5, 4.6))
    for crit, colour in [("Solar radiation", RUST), ("Wind speed", TEAL),
                         ("Water quality", GREEN), ("Rainfall", "#805ad5")]:
        pts = [(float(r["weight_multiplier"]),
                float(r["okinni_minus_aiba"]))
               for r in rows if r["criterion"] == crit]
        ax.plot([p[0] for p in pts], [p[1] for p in pts], marker="o",
                label=crit, color=colour)
    ax.axhline(0, color="black", linewidth=0.8)
    ax.text(3.0, 0.004, "Okinni ahead", ha="right", fontsize=9)
    ax.text(3.0, -0.012, "Aiba ahead", ha="right", fontsize=9)
    ax.set_xlabel("Weight multiplier (1 = published weight, renormalised)")
    ax.set_ylabel("Okinni - Aiba suitability gap")
    ax.set_title("Sensitivity: how much must a weight change to flip the ranking?")
    ax.legend(frameon=False, fontsize=9)
    save(fig, "05_sensitivity.svg")


def main():
    workflow()
    weights_chart()
    ahp_comparison()
    climate_monthly()
    suitability_chart()
    sensitivity_chart()


if __name__ == "__main__":
    main()
