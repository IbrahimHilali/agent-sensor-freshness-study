"""Analyse the comparative study against the pre-registered decision rules (PROTOCOL.md §6).

Usage: python3 analyze_study.py RESULTS_DIR OUT_DIR
Writes OUT_DIR/summary.json, OUT_DIR/verdict.md, OUT_DIR/table.tex and figures.
"""
import glob
import json
import os
import sys
from collections import defaultdict

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

RNG = np.random.default_rng(20261127)
RATES = [100, 1000, 5000]
MIDDLEWARE = ["MQTT", "Zenoh", "ROS2", "MCPpush", "MCPpull"]
LABEL = {"MQTT": "MQTT", "Zenoh": "Zenoh", "ROS2": "ROS 2", "MCPpush": "MCP push",
         "MCPpull": "MCP pull", "MPCC": "MPCC"}
BLUE, ORANGE, AQUA, YELLOW, MAGENTA, GREEN = ("#257de0", "#f47230", "#00b894", "#f2a600",
                                              "#ee7fac", "#008a17")
COLOR = {"MQTT": BLUE, "Zenoh": ORANGE, "ROS2": AQUA, "MCPpush": YELLOW, "MCPpull": MAGENTA,
         "MPCC": GREEN}
INK, INK2, GRID = "#1f1f1f", "#5c5c5c", "#e4e4e4"
plt.rcParams.update({
    "font.family": "serif", "font.serif": ["Latin Modern Roman", "DejaVu Serif"],
    "font.size": 8.5, "axes.spines.top": False, "axes.spines.right": False,
    "axes.edgecolor": INK2, "axes.linewidth": 0.6, "xtick.color": INK2, "ytick.color": INK2,
    "legend.frameon": False, "pdf.fonttype": 3,
})


def load(d):
    data = defaultdict(list)
    for p in glob.glob(os.path.join(d, "*.json")):
        name, rate, _ = os.path.basename(p)[:-5].split("__")
        with open(p) as f:
            data[(name, int(rate))].append(json.load(f))
    return data


def boot(x, n=10000):
    x = np.asarray(x, float)
    if len(x) == 0 or np.any(np.isnan(x)):
        return (float("nan"),) * 3
    idx = RNG.integers(0, len(x), size=(n, len(x)))
    m = np.median(x[idx], axis=1)
    return float(np.median(x)), float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))


def cell(data, name, rate):
    runs = data.get((name, rate), [])
    out = {"n": len(runs)}
    for k in ("useful_fraction", "p50_us", "p99_us", "p999_us", "invalid_delivered",
              "not_received", "stale", "achieved_rate", "rejected"):
        vals = [r[k] if r[k] is not None else np.nan for r in runs]
        out[k] = boot(vals)
    return out


def overlap(a, b):
    return not (a[2] < b[1] or b[2] < a[1])


def decide(S):
    lines = ["# Verdict against the pre-registered rules", ""]
    # Q1
    lines.append("## Q1: are MSP semantics worth carrying on each middleware?")
    q1 = {}
    for mw in MIDDLEWARE:
        ok_all, notes = True, []
        for rate in RATES:
            c1, c2 = S[f"C1-{mw}"][rate], S[f"C2-{mw}"][rate]
            inv2, inv1 = c2["invalid_delivered"][0], c1["invalid_delivered"][0]
            p99ok = c2["p99_us"][0] <= 1.25 * c1["p99_us"][0]
            ufok = c2["useful_fraction"][0] >= c1["useful_fraction"][0] - 0.01
            ok = inv2 == 0 and inv1 > 0 and p99ok and ufok
            ok_all &= ok
            notes.append(f"{rate}/s: invalid C1={inv1:.0f} C2={inv2:.0f}; p99 C2/C1="
                         f"{c2['p99_us'][0] / c1['p99_us'][0]:.2f} ({'ok' if p99ok else 'FAIL'}); "
                         f"useful C1={c1['useful_fraction'][0]:.4f} C2={c2['useful_fraction'][0]:.4f}"
                         f" ({'ok' if ufok else 'FAIL'})")
        q1[mw] = ok_all
        lines.append(f"- **{LABEL[mw]}: {'PASS' if ok_all else 'FAIL'}**")
        lines += [f"  - {n}" for n in notes]
    # Q2
    lines += ["", "## Q2: does the MPCC wire protocol add value beyond the semantics?"]
    wins = 0
    for rate in RATES:
        best = max(MIDDLEWARE, key=lambda mw: S[f"C2-{mw}"][rate]["useful_fraction"][0])
        c2, c3 = S[f"C2-{best}"][rate], S["C3-MPCC"][rate]
        uf_win = (c3["useful_fraction"][0] >= c2["useful_fraction"][0] + 0.02
                  and not overlap(c3["useful_fraction"], c2["useful_fraction"]))
        p99_win = (c3["p99_us"][0] <= 0.8 * c2["p99_us"][0]
                   and not overlap(c3["p99_us"], c2["p99_us"]))
        win = uf_win or p99_win
        wins += win
        lines.append(f"- {rate}/s: best C2 = {LABEL[best]} (useful {c2['useful_fraction'][0]:.4f}, "
                     f"p99 {c2['p99_us'][0]:.0f} µs); C3 useful {c3['useful_fraction'][0]:.4f}, "
                     f"p99 {c3['p99_us'][0]:.0f} µs → {'C3 wins' if win else 'no C3 win'} "
                     f"(useful rule {'met' if uf_win else 'not met'}, p99 rule "
                     f"{'met' if p99_win else 'not met'})")
    q2 = wins >= 2
    lines.append(f"- **Q2: {'separate wire protocol JUSTIFIED' if q2 else 'NO evidence that the wire protocol adds value beyond the semantics'}** ({wins}/3 rates)")
    # Post-hoc sensitivity (NOT pre-registered): the rule picks "the best C2" by useful fraction but
    # does not say how to break ties. Here C3 must beat every C2 whose useful fraction is within
    # 0.001 of the best one.
    lines += ["", "### Post-hoc sensitivity: ties for best C2 (not pre-registered)"]
    cons = 0
    for rate in RATES:
        top = max(S[f"C2-{mw}"][rate]["useful_fraction"][0] for mw in MIDDLEWARE)
        tied = [mw for mw in MIDDLEWARE if S[f"C2-{mw}"][rate]["useful_fraction"][0] >= top - 0.001]
        c3 = S["C3-MPCC"][rate]
        beats = {mw: (c3["p99_us"][0] <= 0.8 * S[f"C2-{mw}"][rate]["p99_us"][0]
                      and not overlap(c3["p99_us"], S[f"C2-{mw}"][rate]["p99_us"])) for mw in tied}
        win = all(beats.values())
        cons += win
        lines.append(f"- {rate}/s: tied best C2 = {', '.join(LABEL[m] for m in tied)}; C3 p99 win against "
                     + ", ".join(f"{LABEL[m]} {'yes' if b else 'no'}" for m, b in beats.items())
                     + f" → {'C3 wins' if win else 'no C3 win'}")
    lines.append(f"- Conservative reading: C3 wins at {cons}/3 rates → "
                 f"{'justified' if cons >= 2 else 'not justified'}.")
    return "\n".join(lines) + "\n", q1, q2


def fig_loss(S, out):
    """Share of sent observations that were NOT useful (log scale): lower is better (v5 review, Mi-07)."""
    fig, axes = plt.subplots(1, 3, figsize=(6.2, 2.5), sharey=True)
    names = [f"C2-{m}" for m in MIDDLEWARE] + ["C3-MPCC"]
    for ax, rate in zip(axes, RATES):
        y = np.arange(len(names))[::-1]
        for i, n in enumerate(names):
            mw = n.split("-")[1]
            m, lo, hi = S[n][rate]["useful_fraction"]
            v, vlo, vhi = (1 - m) * 100, (1 - hi) * 100, (1 - lo) * 100
            ax.barh(y[i], v, color=COLOR[mw], height=0.62, left=0.1)
            ax.errorbar([v], [y[i]], xerr=[[max(0, v - vlo)], [max(0, vhi - v)]],
                        fmt="none", ecolor=INK, elinewidth=0.7, capsize=1.5)
            ax.text(vhi * 1.25, y[i], f"{v:.2g}", va="center", fontsize=6.5, color=INK)
        ax.set_xscale("log")
        ax.set_xlim(0.1, 300)
        ax.axvline(0.5, color=INK2, linewidth=0.6, linestyle=(0, (3, 2)))
        ax.set_title(f"{rate:,}/s", fontsize=8.5, color=INK)
        ax.grid(axis="x", color=GRID, linewidth=0.5)
        ax.set_axisbelow(True)
        ax.set_yticks(y, [LABEL[n.split("-")[1]] for n in names])
    axes[1].set_xlabel("Observations not useful (% of sent, log scale; dashed: 0.5% rejected by design)")
    fig.tight_layout()
    fig.savefig(os.path.join(out, "fig-loss.pdf"))
    plt.close(fig)


def fig_useful(S, out):
    fig, axes = plt.subplots(1, 3, figsize=(6.2, 2.5), sharey=True)
    names = [f"C2-{m}" for m in MIDDLEWARE] + ["C3-MPCC"]
    for ax, rate in zip(axes, RATES):
        y = np.arange(len(names))[::-1]
        for i, n in enumerate(names):
            mw = n.split("-")[1]
            m, lo, hi = S[n][rate]["useful_fraction"]
            ax.barh(y[i], m * 100, color=COLOR[mw], height=0.62)
            ax.errorbar([m * 100], [y[i]], xerr=[[max(0, (m - lo) * 100)], [max(0, (hi - m) * 100)]],
                        fmt="none", ecolor=INK, elinewidth=0.7, capsize=1.5)
            ax.text(max(hi, m) * 100 + 3, y[i], f"{m * 100:.1f}", va="center", fontsize=6.5,
                    color=INK)
        ax.set_xlim(0, 125)
        ax.set_xticks([0, 50, 100])
        ax.set_title(f"{rate:,}/s", fontsize=8.5, color=INK)
        ax.grid(axis="x", color=GRID, linewidth=0.5)
        ax.set_axisbelow(True)
        ax.set_yticks(y, [LABEL[n.split("-")[1]] for n in names])
    axes[1].set_xlabel("Useful observations (% of sent): valid, in order, within 10 ms")
    fig.tight_layout()
    fig.savefig(os.path.join(out, "fig-useful.pdf"))
    plt.close(fig)


def fig_p99(S, out):
    fig, ax = plt.subplots(figsize=(6.2, 2.5))
    names = [f"C2-{m}" for m in MIDDLEWARE] + ["C3-MPCC"]
    x = np.arange(len(RATES))
    w = 0.13
    for i, n in enumerate(names):
        mw = n.split("-")[1]
        med = [S[n][r]["p99_us"][0] / 1000 for r in RATES]
        lo = [S[n][r]["p99_us"][1] / 1000 for r in RATES]
        hi = [S[n][r]["p99_us"][2] / 1000 for r in RATES]
        xs = x + (i - (len(names) - 1) / 2) * (w + 0.01)
        ax.bar(xs, med, w, color=COLOR[mw], label=LABEL[mw])
        ax.errorbar(xs, med, yerr=[np.subtract(med, lo), np.subtract(hi, med)], fmt="none",
                    ecolor=INK, elinewidth=0.6, capsize=1.2)
    ax.set_yscale("log")
    ax.axhline(10, color=INK2, linewidth=0.7, linestyle=(0, (3, 2)))
    ax.text(x[0] - 0.48, 10 * 1.12, "deadline D = 10 ms", ha="left", fontsize=7, color=INK2)
    ax.set_xticks(x, [f"{r:,} obs/s" for r in RATES])
    ax.set_ylabel("p99 latency (ms, log)")
    ax.grid(axis="y", color=GRID, linewidth=0.5)
    ax.set_axisbelow(True)
    ax.legend(ncol=6, loc="upper center", bbox_to_anchor=(0.5, 1.16), fontsize=7.5)
    fig.tight_layout()
    fig.savefig(os.path.join(out, "fig-p99.pdf"))
    plt.close(fig)


def table(S, out):
    rows = []
    order = [f"C{c}-{m}" for m in MIDDLEWARE for c in (1, 2)] + ["C3-MPCC"]
    for rate in RATES:
        rows.append(f"\\multicolumn{{7}}{{@{{}}l}}{{\\emph{{{rate:,} observations/s}}}} \\\\".replace(",", "{,}"))
        for n in order:
            c = S[n][rate]
            cfg, mw = n.split("-")
            uf = c["useful_fraction"]
            rows.append(
                f"{cfg} & {LABEL[mw]} & {uf[0] * 100:.2f} [{uf[1] * 100:.2f}, {uf[2] * 100:.2f}] & "
                f"{c['p50_us'][0] / 1000:.2f} & {c['p99_us'][0] / 1000:.2f} & "
                f"{c['invalid_delivered'][0]:.0f} & {c['not_received'][0]:.0f} \\\\")
        rows.append("\\midrule")
    rows[-1] = ""
    body = "\n".join(rows)
    tex = ("\\begin{tabular}{@{}l l r r r r r@{}}\n\\toprule\n"
           "& Transport & Useful \\% [95\\% CI] & p50 (ms) & p99 (ms) & Invalid & Not recv. \\\\\n"
           "\\midrule\n" + body + "\n\\bottomrule\n\\end{tabular}\n")
    with open(os.path.join(out, "study-table.tex"), "w") as f:
        f.write(tex)


def main():
    d, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    data = load(d)
    names = sorted({k[0] for k in data})
    S = {n: {r: cell(data, n, r) for r in RATES} for n in names}
    verdict, q1, q2 = decide(S)
    with open(os.path.join(out, "verdict.md"), "w") as f:
        f.write(verdict)
    with open(os.path.join(out, "summary.json"), "w") as f:
        json.dump({"cells": {n: {str(r): v for r, v in S[n].items()} for n in names},
                   "q1": q1, "q2": q2}, f, indent=1)
    fig_loss(S, out)
    fig_useful(S, out)
    fig_p99(S, out)
    table(S, out)
    print(verdict)
    for n in names:
        print(n, {r: S[n][r]["n"] for r in RATES})


if __name__ == "__main__":
    main()
