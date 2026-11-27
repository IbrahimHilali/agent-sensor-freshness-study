"""Phase 2 analysis against the pre-registered rules (PROTOCOL.md, Phase 2).

Usage: python3 analyze_phase2.py RESULTS_DIR OUT_DIR
"""
import glob
import json
import os
import re
import sys
from collections import defaultdict

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

RNG = np.random.default_rng(20261128)
RATES = [1000, 5000]
CONDS = ["plain", "tls", "fanout3", "loss1"]
CLABEL = {"plain": "Plain", "tls": "Mutual TLS / SROS2", "fanout3": "3 subscribers",
          "loss1": "1% packet loss"}
C2 = ["C2-MQTT", "C2-Zenoh", "C2-ROS2"]
ALL = C2 + ["C3-MPCC"]
LABEL = {"C2-MQTT": "MQTT", "C2-Zenoh": "Zenoh", "C2-ROS2": "ROS 2", "C3-MPCC": "MPCC"}
COLOR = {"C2-MQTT": "#257de0", "C2-Zenoh": "#f47230", "C2-ROS2": "#00b894", "C3-MPCC": "#008a17"}
INK, INK2, GRID = "#1f1f1f", "#5c5c5c", "#e4e4e4"
plt.rcParams.update({
    "font.family": "serif", "font.serif": ["Latin Modern Roman", "DejaVu Serif"],
    "font.size": 8.5, "axes.spines.top": False, "axes.spines.right": False,
    "axes.edgecolor": INK2, "axes.linewidth": 0.6, "xtick.color": INK2, "ytick.color": INK2,
    "legend.frameon": False, "pdf.fonttype": 3,
})
PAT = re.compile(r"(?P<cfg>C\d-\w+)__(?P<cond>\w+)__(?P<rate>\d+)__r(?P<rep>\d+)(\.s(?P<sub>\d))?\.json$")


def load(d):
    """One value per run; fan-out runs take the worst subscriber."""
    runs = defaultdict(lambda: defaultdict(list))
    for p in glob.glob(os.path.join(d, "*.json")):
        m = PAT.match(os.path.basename(p))
        if not m:
            continue
        with open(p) as f:
            runs[(m["cfg"], m["cond"], int(m["rate"]))][m["rep"]].append(json.load(f))
    data = {}
    for key, reps in runs.items():
        vals = []
        for subs in reps.values():
            vals.append({
                "useful_fraction": min(s["useful_fraction"] for s in subs),
                "p50_us": max(s["p50_us"] for s in subs),
                "p99_us": max(s["p99_us"] for s in subs),
                "invalid_delivered": max(s["invalid_delivered"] for s in subs),
                "not_received": max(s["not_received"] for s in subs),
                "stale": max(s["stale"] for s in subs),
                "nsubs": len(subs),
            })
        data[key] = vals
    return data


def boot(x, n=10000):
    x = np.asarray(x, float)
    if len(x) == 0:
        return (float("nan"),) * 3
    idx = RNG.integers(0, len(x), size=(n, len(x)))
    m = np.median(x[idx], axis=1)
    return float(np.median(x)), float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))


def overlap(a, b):
    return not (a[2] < b[1] or b[2] < a[1])


def main():
    d, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    data = load(d)
    S = {}
    for (cfg, cond, rate), vals in data.items():
        S[(cfg, cond, rate)] = {k: boot([v[k] for v in vals]) for k in vals[0] if k != "nsubs"}
        S[(cfg, cond, rate)]["n"] = len(vals)

    lines = ["# Phase 2 verdict against the pre-registered rules", ""]
    wins_by_cond = {}
    for cond in CONDS:
        lines.append(f"## {CLABEL[cond]}")
        cond_win = True
        for rate in RATES:
            top = max(S[(c, cond, rate)]["useful_fraction"][0] for c in C2)
            tied = [c for c in C2 if S[(c, cond, rate)]["useful_fraction"][0] >= top - 0.001]
            c3 = S[("C3-MPCC", cond, rate)]
            res = []
            for c in tied:
                o = S[(c, cond, rate)]
                uf = (c3["useful_fraction"][0] >= o["useful_fraction"][0] + 0.02
                      and not overlap(c3["useful_fraction"], o["useful_fraction"]))
                p99 = c3["p99_us"][0] <= 0.8 * o["p99_us"][0] and not overlap(c3["p99_us"], o["p99_us"])
                res.append((c, uf or p99, uf, p99))
            win = all(r[1] for r in res)
            cond_win &= win
            lines.append(f"- {rate}/s: best C2 (tied) = {', '.join(LABEL[c] for c in tied)}; "
                         + "; ".join(f"vs {LABEL[c]}: {'win' if w else 'no win'} (useful {'met' if u else 'no'}, p99 {'met' if p else 'no'})"
                                     for c, w, u, p in res) + f" → {'C3 wins' if win else 'no C3 win'}")
            for c in ALL:
                s = S[(c, cond, rate)]
                lines.append(f"  - {LABEL[c]}: useful {s['useful_fraction'][0] * 100:.2f}% "
                             f"[{s['useful_fraction'][1] * 100:.2f}, {s['useful_fraction'][2] * 100:.2f}], "
                             f"p50 {s['p50_us'][0] / 1000:.2f} ms, p99 {s['p99_us'][0] / 1000:.2f} ms "
                             f"[{s['p99_us'][1] / 1000:.2f}, {s['p99_us'][2] / 1000:.2f}], "
                             f"not received {s['not_received'][0]:.0f}, invalid {s['invalid_delivered'][0]:.0f}, n={s['n']}")
        if cond != "plain":
            wins_by_cond[cond] = cond_win
        lines.append(f"- **{CLABEL[cond]}: {'C3 wins' if cond_win else 'no C3 win'}**")
        lines.append("")
    n = sum(wins_by_cond.values())
    lines.append(f"## Q2 overall: C3 wins in {n}/3 new conditions → "
                 f"**{'separate wire protocol supported' if n >= 2 else 'separate wire protocol NOT supported'}**")
    lines += ["", "## Q3: cost of security (TLS or SROS2 vs plain), median ratio"]
    for c in ALL:
        for rate in RATES:
            p, t = S[(c, "plain", rate)], S[(c, "tls", rate)]
            lines.append(f"- {LABEL[c]} {rate}/s: p50 ×{t['p50_us'][0] / p['p50_us'][0]:.2f}, "
                         f"p99 ×{t['p99_us'][0] / p['p99_us'][0]:.2f}, useful {p['useful_fraction'][0] * 100:.2f}% → "
                         f"{t['useful_fraction'][0] * 100:.2f}%")
    verdict = "\n".join(lines) + "\n"
    with open(os.path.join(out, "verdict.md"), "w") as f:
        f.write(verdict)
    with open(os.path.join(out, "summary.json"), "w") as f:
        json.dump({"|".join(map(str, k)): v for k, v in S.items()}, f, indent=1)
    print(verdict)

    # Figure: useful fraction and p99 per condition at 5,000/s and 1,000/s
    fig, axes = plt.subplots(2, 4, figsize=(6.4, 3.6), sharey="row")
    for j, cond in enumerate(CONDS):
        for i, (metric, scale, lab) in enumerate([("useful_fraction", 100, "Useful (%)"),
                                                  ("p99_us", 1e-3, "p99 (ms, log)")]):
            ax = axes[i, j]
            x = np.arange(len(RATES))
            w = 0.19
            for k, c in enumerate(ALL):
                med = [S[(c, cond, r)][metric][0] * scale for r in RATES]
                lo = [S[(c, cond, r)][metric][1] * scale for r in RATES]
                hi = [S[(c, cond, r)][metric][2] * scale for r in RATES]
                xs = x + (k - 1.5) * (w + 0.01)
                ax.bar(xs, med, w, color=COLOR[c], label=LABEL[c])
                ax.errorbar(xs, med, yerr=[np.subtract(med, lo), np.subtract(hi, med)], fmt="none",
                            ecolor=INK, elinewidth=0.5, capsize=1)
            ax.set_xticks(x, ["1k/s", "5k/s"])
            ax.grid(axis="y", color=GRID, linewidth=0.5)
            ax.set_axisbelow(True)
            if metric == "p99_us":
                ax.set_yscale("log")
                ax.axhline(10, color=INK2, linewidth=0.6, linestyle=(0, (3, 2)))
            else:
                ax.set_ylim(0, 105)
            if j == 0:
                ax.set_ylabel(lab)
            if i == 0:
                ax.set_title(CLABEL[cond], fontsize=8, color=INK)
    h, l = axes[0, 0].get_legend_handles_labels()
    fig.legend(h, l, ncol=4, loc="upper center", fontsize=7.5)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    fig.savefig(os.path.join(out, "fig-phase2.pdf"))
    plt.close(fig)


if __name__ == "__main__":
    main()
