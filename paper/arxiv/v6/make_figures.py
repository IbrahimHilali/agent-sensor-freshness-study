"""Figures for paper v6, generated from the phase-5 analysis output (no hand-entered numbers)."""
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "..", "..", "experiments", "comparative-study", "results", "phase5-analysis", "summary.json")
d = json.load(open(SRC))

plt.rcParams.update({"font.family": "serif", "font.size": 8, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.edgecolor": "#888888",
                     "xtick.color": "#444444", "ytick.color": "#444444"})
SESS = [("Session 1", "#257de0", "o"), ("Session 2", "#f47230", "s"), ("Session 3", "#00b894", "D")]
RATIOS = [("Q1: C2/C1", "C2/C1\n(Q1)"), ("payload: C1J/C1", "C1J/C1\npayload"),
          ("check: N/C1J", "N/C1J\ncheck"), ("frame: C2/N", "C2/N\nframe")]
CELLS = [("Zenoh", 1000), ("Zenoh", 5000), ("MQTT", 1000), ("MQTT", 5000)]

fig, axes = plt.subplots(1, 4, figsize=(7.0, 2.4), sharey=True)
for ax, (stack, rate) in zip(axes, CELLS):
    for gi, (key, label) in enumerate(RATIOS):
        ratios = d[f"{stack}|{rate}|{key}"]["ratios"]
        for si, (name, col, mk) in enumerate(SESS):
            r, lo, hi = ratios[si]
            x = gi + (si - 1) * 0.22
            ax.plot([x, x], [lo, hi], color=col, lw=1.2, alpha=0.55, solid_capstyle="round")
            ax.plot([x], [r], marker=mk, ms=4.5, color=col, mec="white", mew=0.8,
                    label=name if gi == 0 else None, ls="none")
    ax.axhline(1.0, color="#999999", lw=0.8)
    ax.axhline(1.25, color="#444444", lw=0.8, ls="--")
    ax.set_xticks(range(4))
    ax.set_xticklabels([lab for _, lab in RATIOS], fontsize=6.5)
    ax.set_yscale("log")
    ax.set_ylim(0.25, 8)
    ax.set_yticks([0.25, 0.5, 1, 1.25, 2, 4, 8])
    ax.set_yticklabels(["0.25", "0.5", "1", "1.25", "2", "4", "8"])
    ax.minorticks_off()
    ax.set_title(f"{stack}, {rate:,}/s", fontsize=8)
    ax.grid(axis="y", color="#eeeeee", lw=0.6)
    ax.set_axisbelow(True)
axes[0].set_ylabel("ratio of median p99 (log)")
axes[0].legend(loc="upper left", fontsize=6.5, frameon=False, handletextpad=0.2)
fig.tight_layout(w_pad=0.6)
fig.savefig(os.path.join(HERE, "figures", "fig-sessions.pdf"))
print("wrote fig-sessions.pdf")
