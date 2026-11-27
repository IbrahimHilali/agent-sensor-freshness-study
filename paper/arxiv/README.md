# MSP paper (arXiv-ready LaTeX source)

`msp-paper.tex` is a self-contained preprint: one file, no external `.bib` and no image files (the figure is TikZ). `msp-paper.pdf` is the compiled version.

Build: `pdflatex msp-paper.tex` twice (needs `texlive-latex-recommended`, `texlive-latex-extra`, `texlive-fonts-recommended`).

Every number in the paper comes from `physical-protocols/docs/benchmarks/` (results 2026-11-26), the checkpoints in `docs/` here, and the internal security review in `docs/security/`. Update the paper if those change. See [PUBLISHING.md](PUBLISHING.md) for how to submit it.
