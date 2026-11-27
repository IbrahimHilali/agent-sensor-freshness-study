# MSP paper (arXiv-ready LaTeX source)

`msp-paper.tex` is the preprint (inline bibliography, TikZ architecture figure). `figures/` holds the generated charts and statistics table it includes. `msp-paper.pdf` is the compiled version.

Build: `pdflatex msp-paper.tex` twice (needs `texlive-latex-recommended`, `texlive-latex-extra`, `texlive-fonts-recommended`). For arXiv, upload `msp-paper.tex` together with the `figures/` folder.

## Statistics and figures
`analysis/runs/run01..10.jsonl` are ten complete runs of `physical-protocols/scripts/bench.sh` at commit `391ce72` (2026-11-27, same 4-vCPU VM). Regenerate the charts and Table 3 with:

```
pip install numpy matplotlib
python3 analysis/analyze.py analysis/runs figures
```

It reports medians across runs, 95% percentile-bootstrap confidence intervals of the median (10,000 resamples, fixed seed) and the coefficient of variation. To add runs, drop more `runNN.jsonl` files into `analysis/runs/`; incomplete runs are skipped.

Known benchmark issue: `ros2_bridge_command_to_status_rtt` no longer measures a round trip since the SR-03 fix (the bridge answers status for IDs it did not submit locally), so the paper leaves it out.

Every number in the paper comes from `physical-protocols/docs/benchmarks/` (results 2026-11-26), the checkpoints in `docs/` here, and the internal security review in `docs/security/`. Update the paper if those change. See [PUBLISHING.md](PUBLISHING.md) for how to submit it.
