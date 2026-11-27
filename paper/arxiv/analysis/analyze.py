"""Statistics and figures for the MSP paper.

Reads N repeated runs of physical-protocols `scripts/bench.sh` (JSON lines, one file
per run), computes per-metric medians across runs, 95% bootstrap confidence intervals
of the median, and the run-to-run coefficient of variation, then writes
`stats.tex` (LaTeX macros + table rows) and the PDF figures used by msp-paper.tex.

Usage: python3 analyze.py RUN_DIR OUT_DIR
"""
import glob
import json
import math
import os
import sys
from collections import defaultdict

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

RNG = np.random.default_rng(20261127)
BLUE, ORANGE, AQUA, YELLOW = "#257de0", "#f47230", "#00b894", "#f2a600"
INK, INK2, GRID = "#1f1f1f", "#5c5c5c", "#e4e4e4"

plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Latin Modern Roman", "CMU Serif", "DejaVu Serif"],
    "mathtext.fontset": "cm",
    "font.size": 8.5,
    "axes.edgecolor": INK2,
    "axes.labelcolor": INK,
    "axes.linewidth": 0.6,
    "xtick.color": INK2,
    "ytick.color": INK2,
    "xtick.major.width": 0.6,
    "ytick.major.width": 0.6,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "legend.frameon": False,
    "pdf.fonttype": 3,
})


def key(rec):
    k = f"{rec['suite']}/{rec['name']}"
    if "payload_bytes" in rec:
        k += f"/{rec['payload_bytes']}"
    return k


def load(run_dir):
    runs = []
    for path in sorted(glob.glob(os.path.join(run_dir, "run*.jsonl"))):
        with open(path) as f:
            recs = [json.loads(line) for line in f if line.strip()]
        if not recs or recs[-1].get("name") != "mtls_observations_to_ros2_durable":
            continue  # incomplete run (still in progress or aborted)
        runs.append({key(r): r for r in recs if r.get("name") != "environment"})
    return runs


def series(runs, k, field):
    return np.array([r[k][field] for r in runs if k in r and field in r[k]], dtype=float)


def boot_ci_median(x, n=10000):
    idx = RNG.integers(0, len(x), size=(n, len(x)))
    meds = np.median(x[idx], axis=1)
    return np.percentile(meds, 2.5), np.percentile(meds, 97.5)


def summarize(x):
    lo, hi = boot_ci_median(x)
    return {
        "n": len(x), "median": float(np.median(x)), "lo": float(lo), "hi": float(hi),
        "min": float(x.min()), "max": float(x.max()),
        "cv": float(np.std(x, ddof=1) / np.mean(x) * 100) if len(x) > 1 else float("nan"),
    }


def fmt(v):
    if v >= 1000:
        return f"{v:,.0f}".replace(",", "{,}")
    if v >= 100:
        return f"{v:.0f}"
    if v >= 10:
        return f"{v:.1f}"
    return f"{v:.2f}"


def style(ax, axis="x"):
    ax.grid(axis=axis, color=GRID, linewidth=0.5, which="major")
    ax.set_axisbelow(True)
    ax.tick_params(length=2.5)


# ------------------------------------------------------------------ figures

def fig_cost_ladder(runs, out):
    """Where the time goes: median cost of single operations, log scale."""
    rows = [
        ("Rust frame decode, 1 KiB", "rust-codec/decode/1024", "ns_per_op", 1e-3),
        ("Rust frame encode, 1 KiB", "rust-codec/encode/1024", "ns_per_op", 1e-3),
        ("Python frame decode, 1 KiB", "python/codec_decode/1024", "ns_per_op", 1e-3),
        ("Rust observation parse", "rust-quic/parse_observation", "ns_per_op", 1e-3),
        ("Rust command envelope parse", "rust-quic/parse_envelope_submit", "ns_per_op", 1e-3),
        ("Ledger status read (Rust)", "rust-quic/ledger_status_advancing_clock", "ns_per_op", 1e-3),
        ("Plain TCP echo, no TLS", "python/tcp_plain_echo_rtt", "p50_us", 1),
        ("MRP status round trip, QUIC", "rust-quic/quic_lifecycle_status_rtt", "p50_us", 1),
        ("Durable ledger submit (Rust)", "rust-quic/ledger_submit_durable_n2000", "ns_per_op", 1e-3),
        ("MRP submit round trip, QUIC", "rust-quic/quic_lifecycle_submit_rtt", "p50_us", 1),
        ("QUIC mutual-TLS handshake", "rust-quic/quic_mtls_handshake", "p50_us", 1),
    ]
    labels, med, lo, hi, cats = [], [], [], [], []
    for label, k, f, scale in rows:
        s = summarize(series(runs, k, f) * scale)
        labels.append(label)
        med.append(s["median"]); lo.append(s["median"] - s["min"]); hi.append(s["max"] - s["median"])
        cats.append("enc" if ("frame" in label or "parse" in label) else
                    "io" if ("Ledger" in label or "ledger" in label) else "net")
    colors = {"enc": BLUE, "io": ORANGE, "net": AQUA}
    fig, ax = plt.subplots(figsize=(5.6, 3.0))
    y = np.arange(len(labels))
    for i in range(len(labels)):
        ax.barh(y[i], med[i], height=0.62, color=colors[cats[i]], left=0)
    ax.errorbar(med, y, xerr=[lo, hi], fmt="none", ecolor=INK, elinewidth=0.7, capsize=1.8)
    ax.set_xscale("log")
    ax.set_xlim(0.01, 10000)
    ax.set_yticks(y, labels)
    ax.set_xlabel("Median time per operation (log scale)")
    ax.set_xticks([0.01, 0.1, 1, 10, 100, 1000, 10000],
                  ["10 ns", "100 ns", "1 µs", "10 µs", "100 µs", "1 ms", "10 ms"])
    for i, m in enumerate(med):
        ax.text(m * (1 + 0) + 0, y[i], "", va="center")
    style(ax, "x")
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color=BLUE, label="Encoding and parsing"),
                       Patch(color=ORANGE, label="Local storage"),
                       Patch(color=AQUA, label="Network round trip")],
              loc="lower right", fontsize=7.5)
    fig.tight_layout()
    fig.savefig(os.path.join(out, "fig-cost-ladder.pdf"))
    plt.close(fig)


def fig_percentiles(runs, out):
    """p50/p95/p99 per round trip, median across runs with min-max range."""
    rows = [
        ("QUIC handshake (Rust)", "rust-quic/quic_mtls_handshake"),
        ("mTLS handshake (Python)", "python/mtls_handshake"),
        ("Submit, QUIC (Rust)", "rust-quic/quic_lifecycle_submit_rtt"),
        ("Submit, mTLS (Python)", "python/mtls_lifecycle_submit_rtt"),
        ("Status, QUIC (Rust)", "rust-quic/quic_lifecycle_status_rtt"),
        ("Status, mTLS (Python)", "python/mtls_lifecycle_status_rtt"),
    ]
    pcts = [("p50_us", "p50", BLUE, "o"), ("p95_us", "p95", ORANGE, "s"), ("p99_us", "p99", AQUA, "D")]
    fig, ax = plt.subplots(figsize=(5.6, 2.6))
    y = np.arange(len(rows))[::-1]
    for j, (field, name, color, marker) in enumerate(pcts):
        off = (j - 1) * 0.22
        for i, (label, k) in enumerate(rows):
            x = series(runs, k, field) / 1000.0
            m = np.median(x)
            ax.plot([x.min(), x.max()], [y[i] + off] * 2, color=color, linewidth=1.6,
                    solid_capstyle="round", alpha=0.45)
            ax.plot([m], [y[i] + off], marker=marker, markersize=4.2, color=color,
                    markeredgecolor="white", markeredgewidth=0.6,
                    label=name if i == 0 else None, linestyle="none")
    ax.set_yticks(y, [r[0] for r in rows])
    ax.set_xlabel("Latency (ms)")
    ax.set_xlim(left=0)
    style(ax, "x")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.13), ncol=3, fontsize=7.5)
    fig.tight_layout()
    fig.savefig(os.path.join(out, "fig-percentiles.pdf"))
    plt.close(fig)


def fig_codec_scaling(runs, out):
    """Frame decode cost vs payload size, Rust vs Python, log-log."""
    sizes = [0, 64, 1024, 65536]
    fig, ax = plt.subplots(figsize=(2.75, 2.3))
    for label, pre, color, marker in [("Python", "python/codec_decode", ORANGE, "s"),
                                      ("Rust", "rust-codec/decode", BLUE, "o")]:
        med = [np.median(series(runs, f"{pre}/{s}", "ns_per_op")) for s in sizes]
        xs = [max(s, 16) for s in sizes]
        ax.plot(xs, med, color=color, linewidth=1.6, marker=marker, markersize=4,
                markeredgecolor="white", markeredgewidth=0.6)
        ax.text(xs[1] * 0.6, med[1] * (1.45 if label == "Python" else 0.55), label,
                color=INK, fontsize=7.5)
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_xticks([16, 64, 1024, 65536], ["0", "64 B", "1 KiB", "64 KiB"])
    ax.minorticks_off()
    ax.set_xlabel("Payload size")
    ax.set_ylabel("Decode time per frame (ns)")
    style(ax, "y")
    fig.tight_layout()
    fig.savefig(os.path.join(out, "fig-codec.pdf"))
    plt.close(fig)


def fig_throughput(runs, out):
    """QUIC observation throughput: one frame per stream vs batched, memory vs durable."""
    groups = ["In-memory store", "Durable store"]
    single = [np.median(series(runs, "rust-quic/quic_observations_single_frame_streams", "per_s")),
              np.median(series(runs, "rust-quic/quic_observations_single_frame_streams_durable", "per_s"))]
    batched = [np.median(series(runs, "rust-quic/quic_observations_memory", "per_s")),
               np.median(series(runs, "rust-quic/quic_observations_durable", "per_s"))]
    fig, ax = plt.subplots(figsize=(2.75, 2.3))
    x = np.arange(2)
    w = 0.36
    ax.bar(x - w / 2 - 0.01, single, w, color=ORANGE, label="1 frame per stream")
    ax.bar(x + w / 2 + 0.01, batched, w, color=BLUE, label="up to 256 frames per stream")
    for xi, v in zip(x - w / 2 - 0.01, single):
        ax.text(xi, v * 1.15, f"{v:,.0f}", ha="center", fontsize=7, color=INK)
    for xi, v in zip(x + w / 2 + 0.01, batched):
        ax.text(xi, v * 1.15, f"{v:,.0f}", ha="center", fontsize=7, color=INK)
    ax.set_yscale("log")
    ax.set_ylim(10, 100000)
    ax.set_xticks(x, groups)
    ax.set_ylabel("Observations per second (log)")
    style(ax, "y")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.22), fontsize=7, ncol=1)
    fig.tight_layout()
    fig.savefig(os.path.join(out, "fig-throughput.pdf"))
    plt.close(fig)


# ------------------------------------------------------------------ stats table

TABLE = [
    ("Rust frame encode, 1 KiB", "rust-codec/encode/1024", "ns_per_op", "ns"),
    ("Rust frame decode, 1 KiB", "rust-codec/decode/1024", "ns_per_op", "ns"),
    ("Python frame decode, 1 KiB", "python/codec_decode/1024", "ns_per_op", "ns"),
    ("Ledger status read, Rust", "rust-quic/ledger_status_advancing_clock", "ns_per_op", "ns"),
    ("Durable ledger submit, Rust", "rust-quic/ledger_submit_durable_n2000", "ns_per_op", "ns"),
    ("Durable ledger submit, Python", "python/ledger_submit_durable_n2000", "ns_per_op", "ns"),
    ("QUIC handshake p50", "rust-quic/quic_mtls_handshake", "p50_us", "µs"),
    ("QUIC submit RTT p50", "rust-quic/quic_lifecycle_submit_rtt", "p50_us", "µs"),
    ("QUIC submit RTT p99", "rust-quic/quic_lifecycle_submit_rtt", "p99_us", "µs"),
    ("QUIC status RTT p50", "rust-quic/quic_lifecycle_status_rtt", "p50_us", "µs"),
    ("QUIC status RTT p99", "rust-quic/quic_lifecycle_status_rtt", "p99_us", "µs"),
    ("mTLS status RTT p50, Python", "python/mtls_lifecycle_status_rtt", "p50_us", "µs"),
    ("mTLS status RTT p99, Python", "python/mtls_lifecycle_status_rtt", "p99_us", "µs"),
    ("QUIC observations, batched, memory", "rust-quic/quic_observations_memory", "per_s", "obs/s"),
    ("QUIC observations, batched, durable", "rust-quic/quic_observations_durable", "per_s", "obs/s"),
    ("Python mTLS observations, durable", "python/mtls_observations_to_ros2_durable", "per_s", "obs/s"),
]


def stats_tex(runs, out):
    lines = []
    cvs = []
    for label, k, f, unit in TABLE:
        x = series(runs, k, f)
        if unit == "ns" and np.median(x) >= 10000:
            x = x / 1000.0
            unit = "µs"
        s = summarize(x)
        cvs.append((label, s["cv"]))
        unit_tex = unit.replace("µs", r"\textmu s").replace("/s", r"s$^{-1}$")
        lines.append(f"{label} & {unit_tex} & {fmt(s['median'])} & "
                     f"[{fmt(s['lo'])}, {fmt(s['hi'])}] & {fmt(s['min'])}--{fmt(s['max'])} & "
                     f"{s['cv']:.1f} \\\\")
    with open(os.path.join(out, "stats-table.tex"), "w") as f:
        f.write("\\begin{tabular}{@{}l l r c r r@{}}\n\\toprule\n"
                "Measurement & Unit & Median & 95\\% CI & Range & CV (\\%) \\\\\n\\midrule\n")
        f.write("\n".join(lines) + "\n\\bottomrule\n\\end{tabular}\n")
    with open(os.path.join(out, "stats-macros.tex"), "w") as f:
        f.write(f"\\newcommand{{\\benchruns}}{{{len(runs)}}}\n")
    return cvs


def main():
    run_dir, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    runs = load(run_dir)
    fig_cost_ladder(runs, out)
    fig_percentiles(runs, out)
    fig_codec_scaling(runs, out)
    fig_throughput(runs, out)
    cvs = stats_tex(runs, out)
    print(f"runs: {len(runs)}")
    for label, cv in cvs:
        print(f"  CV {cv:5.1f}%  {label}")


if __name__ == "__main__":
    main()
