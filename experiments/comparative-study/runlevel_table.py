"""Run-level values behind the decisive cells (appendix table of the paper).

Usage: python3 runlevel_table.py OUT.tex
"""
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(HERE, "results")
CELLS = [
    ("1", "plain", "5000", "C1-ROS2", "phase1/C1-ROS2__5000__r{}.json"),
    ("1", "plain", "5000", "C2-ROS2", "phase1/C2-ROS2__5000__r{}.json"),
    ("1", "plain", "5000", "C2-MQTT", "phase1/C2-MQTT__5000__r{}.json"),
    ("1", "plain", "5000", "C2-Zenoh", "phase1/C2-Zenoh__5000__r{}.json"),
    ("1", "plain", "5000", "C3-MPCC", "phase1/C3-MPCC__5000__r{}.json"),
]
for cond, rates in [("tls", ["1000", "5000"]), ("fanout3", ["5000"]), ("loss1", ["1000", "5000"])]:
    for rate in rates:
        for cfg in ["C2-MQTT", "C2-Zenoh", "C2-ROS2", "C3-MPCC"]:
            CELLS.append(("2", cond, rate, cfg, f"phase2/{cfg}__{cond}__{rate}__r{{}}"))
LABEL = {"plain": "plain", "tls": "TLS", "fanout3": "3 subs", "loss1": "1\\% loss"}


def run_value(pat, rep):
    if pat.endswith(".json"):
        files = [os.path.join(R, pat.format(rep))]
    else:
        files = glob.glob(os.path.join(R, pat.format(rep) + ".json")) or \
            sorted(glob.glob(os.path.join(R, pat.format(rep) + ".s*.json")))
    subs = [json.load(open(f)) for f in files]
    return min(s["useful_fraction"] for s in subs), max(s["p99_us"] for s in subs)


rows = []
for ph, cond, rate, cfg, pat in CELLS:
    vals = [run_value(pat, r) for r in range(1, 6)]
    u = " ".join(f"{v[0] * 100:.1f}" for v in vals)
    p = " ".join(f"{v[1] / 1000:.2f}" for v in vals)
    rows.append(f"{ph} & {LABEL[cond]} & {int(rate):,} & {cfg} & {u} & {p} \\\\")
with open(sys.argv[1], "w") as f:
    f.write("\\begin{tabular}{clrlll}\n\\toprule\nPh. & Cond. & Rate & Config. & Useful \\% (runs 1--5) & p99 ms (runs 1--5) \\\\\n\\midrule\n")
    f.write("\n".join(rows).replace(",", "{,}") + "\n\\bottomrule\n\\end{tabular}\n")
print("\n".join(rows))
