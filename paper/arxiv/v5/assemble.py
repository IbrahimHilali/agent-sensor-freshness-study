"""Assemble paper v5 from the v4 source (appendix material) and the new main-text parts in v5/."""
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "msp-paper-v4.tex")
OUT = os.path.join(HERE, "..", "msp-paper.tex")
v4 = open(SRC).read()


def part(name):
    return open(os.path.join(HERE, name)).read()


def between(a, b):
    i = v4.index(a)
    j = v4.index(b, i)
    return v4[i:j]


pre = v4[:v4.index("\\title{")]
design = between("\\section{Design}", "\\section{Implementation and testing method}")
impl = between("\\section{Implementation and testing method}", "\\section{What fault injection found}")
faults_old = between("\\section{What fault injection found}", "\\section{Evaluation}")
evaluation = between("\\section{Evaluation}", "\\section{A pre-registered comparison")
review = between("\\section{Internal security review}", "\\section{Codec and batching measurements}")
codec = between("\\section{Codec and batching measurements}", "\\section{Run-level values behind the decisive cells}")
runlevel = between("\\section{Run-level values behind the decisive cells}", "\\clearpage\n\\begin{thebibliography}")
study_table = between("\\begin{table}[t]\n\\centering\n\\scriptsize\n\\caption{All 33 cells", "\\end{table}") + "\\end{table}\n"
phase4_table = between("\\begin{table}[t]\n\\centering\n\\scriptsize\n\\caption{Phase 4:", "\\end{table}") + "\\end{table}\n"
bib = v4[v4.index("\\begin{thebibliography}"):]

# --- appendix A: prototype design
design = design.replace("\\section{Design}\n\\label{sec:design}",
                        "\\section{Prototype design}\n\\label{app:design}\n\\label{sec:design}")
# --- appendix B: testing (implementation + the two non-durability findings)
extra = faults_old[faults_old.index("\\paragraph{A damaged file"):]
impl = impl.replace("\\section{Implementation and testing method}",
                    "\\section{Implementation and testing}\n\\label{app:testing}") + "\n" + extra
# --- appendix C: microbenchmarks + codec
evaluation = evaluation.replace("\\section{Evaluation}", "\\section{Microbenchmarks of the prototype}\n\\label{app:micro}")
codec = codec.replace("\\section{Codec and batching measurements}\n\\label{app:codec}",
                      "\\subsection{Codec and batching}\n\\label{app:codec}")
# --- appendix E: run-level + full phase-1 table + phase-5 sessions
runlevel = runlevel.replace("\\section{Run-level values behind the decisive cells}",
                            "\\section{Per-cell and run-level values}") + "\n" + study_table.replace("[t]", "[h]") + "\n" + part("app-phase5.tex")

body = part("title.tex") + part("front.tex") + part("design.tex") + part("results.tex").replace("@@PHASE4TABLE@@", phase4_table) \
    + part("agent.tex") + part("durability.tex") + part("end.tex")
appendix = "\\appendix\n\n" + design + impl + evaluation + codec + review + runlevel
bib = re.sub(r"\\bibitem\{mcp2025\}.*?\n\n", lambda m: part("bib-new.tex"), bib, count=1, flags=re.S)
doc = pre + body + "\n" + appendix + "\n\\clearpage\n" + bib
doc = doc.replace("\\cite{mcp2025}", "\\cite{mcp2026}").replace(",mcp2025}", ",mcp2026}")

FIXES = [
    ("\\input{figures/stats-table.tex}", "\\setlength{\\tabcolsep}{3pt}\n\\input{figures/stats-table.tex}"),
    ("MPCC is deliberately boring. Each frame", "MPCC is intentionally minimal. Each frame"),
    ("the gap between a submit and a status read is almost exactly one durable write: about 1.7\\,ms at the median over QUIC.",
     "the gap between a submit and a status read is about 1.7\\,ms at the median over QUIC, of which a durable write accounts for about 1.3\\,ms."),
    ("Only the supervisor holds a reference to the device.}",
     "Only the supervisor holds a reference to the device. The study's receivers (Section~\\ref{sec:design-study}) kept their state in memory except where stated.}"),
    ("Invalid: duplicate or out-of-order observations the consumer accepted.",
     "Invalid: duplicate or out-of-order observations the consumer accepted (median per run)."),
]
for a, b in FIXES:
    assert doc.count(a) == 1, a
    doc = doc.replace(a, b)
open(OUT, "w").write(doc)
left = re.findall(r"@@[A-Z0-9_]+@@", doc)
print("placeholders left:", sorted(set(left)))
