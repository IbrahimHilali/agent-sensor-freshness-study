"""Phase 5 analysis (PROTOCOL.md, Phase 5a/5b): payload control, session replication, durable receiver.

Usage: python3 analyze_phase5.py RESULTS_DIR OUT_DIR TEX_DIR
"""
import json
import math
import os
import sys

import numpy as np

RNG = np.random.default_rng(20261131)
STACKS, RATES, SESSIONS = ["Zenoh", "MQTT"], [1000, 5000], [1, 2, 3]
RATIOS = [("Q1: C2/C1", "C2", "C1"), ("payload: C1J/C1", "C1J", "C1"),
          ("check: N/C1J", "N", "C1J"), ("frame: C2/N", "C2", "N")]


def load(d, s, cfg, rate):
    out = []
    for r in range(1, 6):
        p = os.path.join(d, f"s{s}", f"{cfg}__{rate}__r{r}.json")
        if os.path.exists(p):
            out.append(json.load(open(p)))
    return out


def ratio_ci(a, b, n=10000):
    a, b = np.asarray(a, float), np.asarray(b, float)
    ia = RNG.integers(0, len(a), (n, len(a)))
    ib = RNG.integers(0, len(b), (n, len(b)))
    r = np.median(a[ia], axis=1) / np.median(b[ib], axis=1)
    return float(np.median(a) / np.median(b)), float(np.percentile(r, 2.5)), float(np.percentile(r, 97.5))


def os_ci(x, conf=0.95):
    """Distribution-free CI for the median from order statistics (symmetric, coverage >= conf if possible)."""
    x = sorted(x)
    n = len(x)
    best = (x[0], x[-1], 1 - 2 * 0.5 ** n)
    for k in range(1, n // 2):
        cov = 1 - 2 * sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n
        if cov >= conf:
            best = (x[k], x[n - 1 - k], cov)
    return best


def varcomp(groups):
    """One-way random effects on log values: share of variance between sessions."""
    k = len(groups)
    n = len(groups[0])
    allv = np.concatenate(groups)
    gm = allv.mean()
    msb = n * sum((g.mean() - gm) ** 2 for g in groups) / (k - 1)
    msw = sum(((g - g.mean()) ** 2).sum() for g in groups) / (k * (n - 1))
    sb = max(0.0, (msb - msw) / n)
    return sb / (sb + msw) if sb + msw > 0 else 0.0, msb / msw if msw > 0 else float("inf")


def main():
    d, out, tex = sys.argv[1:4]
    os.makedirs(out, exist_ok=True)
    L = ["# Phase 5a/5b verdict", ""]
    rows, vrows, summary = [], [], {}
    for st in STACKS:
        for rate in RATES:
            data = {s: {c: load(d, s, f"{c}-{st}", rate) for c in ["C1", "C1J", "N", "C2"]} for s in SESSIONS}
            L.append(f"## {st} {rate}/s")
            for c in ["C1", "C1J", "N", "C2"]:
                pooled = [r["p99_us"] / 1000 for s in SESSIONS for r in data[s][c]]
                lo, hi, cov = os_ci(pooled)
                inval = sum(r["invalid_delivered"] for s in SESSIONS for r in data[s][c])
                useful = float(np.median([r["useful_fraction"] for s in SESSIONS for r in data[s][c]]))
                vc, F = varcomp([np.log([r["p99_us"] for r in data[s][c]]) for s in SESSIONS])
                per = [float(np.median([r["p99_us"] / 1000 for r in data[s][c]])) for s in SESSIONS]
                L.append(f"- {c}: p99 per session {[round(p, 3) for p in per]} ms; pooled median {np.median(pooled):.3f} "
                         f"[{lo:.3f}, {hi:.3f}] ({cov * 100:.1f}% OS-CI); useful {useful * 100:.2f}%; invalid {inval}; "
                         f"between-session share of log-p99 variance {vc * 100:.0f}% (F={F:.2f})")
                vrows.append(f"{st} & {rate:,} & {c} & " + " & ".join(f"{p:.2f}" for p in per)
                             + f" & {np.median(pooled):.2f} [{lo:.2f}, {hi:.2f}] & {vc * 100:.0f}\\% & {inval} \\\\")
                summary[f"{st}|{rate}|{c}"] = {"per_session_p99_ms": per, "pooled": [float(np.median(pooled)), lo, hi, cov],
                                              "between_share": vc, "invalid": inval, "useful": useful}
            for lab, a, b in RATIOS:
                rs = [ratio_ci([r["p99_us"] for r in data[s][a]], [r["p99_us"] for r in data[s][b]]) for s in SESSIONS]
                over = [r[0] > 1.25 for r in rs]
                if lab.startswith("Q1"):
                    verdict = ("stable fail" if all(over) else "stable pass" if not any(over) else "unstable")
                elif lab.startswith("payload") or lab.startswith("check"):
                    verdict = "cost > 1.25 in all sessions" if all(over) else "not attributed"
                else:
                    verdict = "frame > 1.25 in all sessions" if all(over) else "no stable frame cost"
                L.append(f"- {lab}: " + "; ".join(f"s{s} {r[0]:.2f} [{r[1]:.2f}, {r[2]:.2f}]" for s, r in zip(SESSIONS, rs))
                         + f" → **{verdict}**")
                rows.append(f"{st} & {rate:,} & {lab} & " + " & ".join(f"{r[0]:.2f} [{r[1]:.2f}, {r[2]:.2f}]" for r in rs)
                            + f" & {verdict} \\\\")
                summary[f"{st}|{rate}|{lab}"] = {"ratios": rs, "verdict": verdict}
            rows.append("\\addlinespace")
            L.append("")
    # 5b durable
    L.append("## 5b durable receiver (D-Zenoh, session 1)")
    for rate in [100, 1000]:
        rs = load(d, 1, "D-Zenoh", rate)
        if rs:
            u = float(np.median([r["useful_fraction"] for r in rs]))
            p = float(np.median([r["p99_us"] for r in rs])) / 1000
            p50 = float(np.median([r["p50_us"] for r in rs])) / 1000
            inv = sum(r["invalid_delivered"] for r in rs)
            L.append(f"- {rate}/s: useful {u * 100:.2f}%, p50 {p50:.2f} ms, p99 {p:.2f} ms, invalid {inv}, n={len(rs)}, "
                     f"useful runs {[round(r['useful_fraction'] * 100, 1) for r in rs]}")
            summary[f"D|{rate}"] = {"useful": u, "p50_ms": p50, "p99_ms": p, "invalid": inv}
    with open(os.path.join(out, "verdict.md"), "w") as f:
        f.write("\n".join(L) + "\n")
    with open(os.path.join(out, "summary.json"), "w") as f:
        json.dump(summary, f, indent=1)
    with open(os.path.join(tex, "phase5-ratios.tex"), "w") as f:
        f.write("\\begin{tabular}{lrllll l}\n\\toprule\nStack & Rate & p99 ratio & Session 1 & Session 2 & Session 3 & Verdict \\\\\n\\midrule\n"
                + "\n".join(rows[:-1]).replace(",000", "{,}000") + "\n\\bottomrule\n\\end{tabular}\n")
    with open(os.path.join(tex, "phase5-sessions.tex"), "w") as f:
        f.write("\\begin{tabular}{lrlrrrlrr}\n\\toprule\nStack & Rate & Config. & S1 & S2 & S3 & Pooled [OS-CI] & Between & Invalid \\\\\n\\midrule\n"
                + "\n".join(vrows).replace(",000", "{,}000") + "\n\\bottomrule\n\\end{tabular}\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
