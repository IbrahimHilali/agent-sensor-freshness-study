"""Phase 4 analysis (PROTOCOL.md, Phase 4): native-message baseline.

Usage: python3 analyze_phase4.py RESULTS_DIR OUT_DIR TABLE_TEX
"""
import glob
import json
import os
import sys

import numpy as np

RNG = np.random.default_rng(20261130)
STACKS = ["Zenoh", "MQTT"]
RATES = [1000, 5000]


def boot(x, n=10000):
    x = np.asarray(x, float)
    idx = RNG.integers(0, len(x), size=(n, len(x)))
    m = np.median(x[idx], axis=1)
    return float(np.median(x)), float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))


def runs(d, cfg, rate):
    out = []
    for r in range(1, 6):
        p = os.path.join(d, f"{cfg}__{rate}__r{r}.json")
        if os.path.exists(p):
            out.append(json.load(open(p)))
    return out


def main():
    d, out, tex = sys.argv[1:4]
    os.makedirs(out, exist_ok=True)
    L = ["# Phase 4 verdict (native-message baseline)", ""]
    rows = []
    for st in STACKS:
        ok_all = True
        for rate in RATES:
            cell = {}
            for kind in ["C1", "N", "C2"]:
                rs = runs(d, f"{kind}-{st}", rate)
                cell[kind] = {
                    "n": len(rs),
                    "useful": boot([r["useful_fraction"] for r in rs]),
                    "p99": boot([r["p99_us"] for r in rs]),
                    "p50": boot([r["p50_us"] for r in rs]),
                    "invalid": int(sum(r["invalid_delivered"] for r in rs)),
                    "p99_runs": [round(r["p99_us"] / 1000, 2) for r in rs],
                }
            n, c2, c1 = cell["N"], cell["C2"], cell["C1"]
            ok = (n["invalid"] == 0 and n["useful"][0] >= c2["useful"][0] - 0.01
                  and n["p99"][0] <= 1.25 * c2["p99"][0])
            ok_all &= ok
            L.append(f"- {st} {rate}/s: N invalid {n['invalid']}, useful N {n['useful'][0] * 100:.2f}% vs C2 "
                     f"{c2['useful'][0] * 100:.2f}%, p99 N {n['p99'][0] / 1000:.3f} ms vs C2 {c2['p99'][0] / 1000:.3f} ms "
                     f"(ratio {n['p99'][0] / c2['p99'][0]:.2f}), N/C1 p99 {n['p99'][0] / c1['p99'][0]:.2f}, "
                     f"C2/C1 p99 {c2['p99'][0] / c1['p99'][0]:.2f} → {'frame not needed' if ok else 'frame contributes'}")
            for k in ["C1", "N", "C2"]:
                c = cell[k]
                L.append(f"  - {k}: useful {c['useful'][0] * 100:.2f}% [{c['useful'][1] * 100:.2f}, {c['useful'][2] * 100:.2f}], "
                         f"p50 {c['p50'][0] / 1000:.3f} ms, p99 {c['p99'][0] / 1000:.3f} ms [{c['p99'][1] / 1000:.3f}, {c['p99'][2] / 1000:.3f}], "
                         f"invalid {c['invalid']}, runs p99 {c['p99_runs']}, n={c['n']}")
                lab = {"C1": "C1 (bare value)", "N": "N (plain fields + check)", "C2": "C2 (MPCC frame + check)"}[k]
                rows.append(f"{st} & {rate:,} & {lab} & {c['invalid']} & {c['useful'][0] * 100:.2f} & "
                            f"{c['p99'][0] / 1000:.2f} [{c['p99'][1] / 1000:.2f}, {c['p99'][2] / 1000:.2f}] & "
                            + " ".join(f"{v:.2f}" for v in c["p99_runs"]) + " \\\\")
            rows.append("\\addlinespace")
        L.append(f"- **{st}: {'custom frame NOT needed for the benefit' if ok_all else 'frame contributes'}**")
        L.append("")
    with open(os.path.join(out, "verdict.md"), "w") as f:
        f.write("\n".join(L) + "\n")
    with open(tex, "w") as f:
        f.write("\\begin{tabular}{lrlrrll}\n\\toprule\nStack & Rate & Configuration & Invalid & Useful \\% & p99 ms [95\\% CI] & p99 ms, runs 1--5 \\\\\n\\midrule\n")
        f.write("\n".join(rows[:-1]).replace(",", "{,}") + "\n\\bottomrule\n\\end{tabular}\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
