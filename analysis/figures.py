"""Draw the charts.

Usage: python analysis/figures.py data/survey.csv
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from analyze import EVENTS, power, run

RED, GRAY = "#CC0000", "#8A8A8A"
plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False})


def by_event_chart(by_event, p_interaction, out):
    d = by_event[by_event.outcome == "index"].set_index("event").loc[EVENTS[::-1]]
    fig, ax = plt.subplots(figsize=(8, 3.6))
    ax.axvline(0, color="black", lw=1)
    for y, (_, r) in enumerate(d.iterrows()):
        color = RED if r.p < 0.05 else GRAY
        ax.plot([r.ci_low, r.ci_high], [y, y], color=color, lw=2.5)
        ax.plot(r.effect, y, "o", color=color, ms=9)
        ax.annotate(f"{r.effect:+.2f} (p = {r.p:.3f})", (r.effect, y), xytext=(0, 10),
                    textcoords="offset points", ha="center", color=color,
                    bbox=dict(facecolor="white", edgecolor="none", pad=1.5))
    ax.set(yticks=range(len(d)), yticklabels=d.index, ylim=(-0.5, len(d) - 0.4),
           xlabel="Effect of the meme poster on the 0-10 rating (95% CI)")
    ax.set_title(f"Meme effect by event (difference across events: p = {p_interaction:.3f})",
                 loc="left", fontsize=12)
    fig.savefig(out / "effect_by_event.png", dpi=180, bbox_inches="tight")


def power_chart(p, estimate, n, out):
    x = np.linspace(0, 3, 200)
    fig, ax = plt.subplots(figsize=(8, 3.6))
    ax.plot(x, [power(p["sd"], n, e)["power_at_estimate"] for e in x], color=RED, lw=2.5)
    ax.axhline(0.8, color=GRAY, ls=":", lw=1)
    ax.plot(p["min_detectable_effect"], 0.8, "o", color=RED, ms=8)
    ax.annotate(f"80% power at {p['min_detectable_effect']:.2f} points",
                (p["min_detectable_effect"], 0.8), xytext=(10, -18), textcoords="offset points")
    ax.plot(estimate, p["power_at_estimate"], "o", color="black", ms=8)
    ax.annotate(f"Our average effect ({estimate:+.2f}): {p['power_at_estimate']:.0%} power",
                (estimate, p["power_at_estimate"]), xytext=(12, -8), textcoords="offset points")
    ax.set(xlabel="True effect (points on the 0-10 scale)", ylabel="Chance of detecting it",
           ylim=(0, 1.02), xlim=(0, 3))
    ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1))
    ax.set_title(f"What {n} students per group can detect", loc="left", fontsize=12)
    fig.savefig(out / "power.png", dpi=180, bbox_inches="tight")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    results, _, by_event, _ = run(sys.argv[1])
    out = Path("results") / Path(sys.argv[1]).stem
    out.mkdir(parents=True, exist_ok=True)
    by_event_chart(by_event, results["event_interaction_p"], out)
    power_chart(results["power"], results["average_effect"]["index"]["effect"],
                results["per_arm"]["treatment"], out)
