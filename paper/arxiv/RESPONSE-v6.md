# Version 6: rewritten from scratch against the v4 review roadmap

Version 6 is a new manuscript (`paper/arxiv/v6/paper.tex`), written from the data, code and pre-registered plans rather than edited from earlier text. It follows the outline in Section 19 of the review and keeps every evidence item added for v5 (phase 5). Point-by-point status of the roadmap is unchanged from `RESPONSE-v5.md`; this note lists what the rewrite changed on top.

## What is new in v6
- **Title:** *Sequence and Freshness Checks for Agent-Facing Sensor Streams: A Pre-Registered Measurement over MQTT, Zenoh, ROS 2 and MCP* (logged post hoc in PROTOCOL.md).
- **Abstract** at 200 words: question, setting (635 timed runs, five phases), three findings, caveats (single host, loopback, mostly unauthenticated in-memory receivers).
- **One contribution, stated as a measurement.** Main text is 12 pages; the prototype is one appendix page (P3.1, M-04).
- **Threat model first** (Section 3): three fault classes and a formal acceptance predicate, before any result (P3.3, P3.4, M-08).
- **Method section** with a configuration table (C1, C1J, N, C2, C3, D × five stacks), metrics with the by-construction caveat stated where invalid deliveries are defined (P1.3, M-01), and a phase table with plan commits and run counts.
- **New figure** of the phase-5 ratios per session with bootstrap intervals (`v6/make_figures.py`, generated from `summary.json`), replacing the ratio table (P2.2, P2.7, M-02).
- **Discussion** with four design recommendations drawn only from the data, and a paragraph on the two early readings (dedicated path; Python check cost) that later phases overturned.
- **Review history removed** from the main text (P5.5).
- Precision fixes found while re-deriving from data: the Q1 tail cost is "at most about 2 ms at p99" (MCP push at 5,000/s), not "below a millisecond"; MCP pull's loss is described as consistent with slow tool round trips (not timed separately); the Rust QUIC durable path carries up to 256 frames per stream but persists each frame, so it is not described as batched commits.

## Still not done (needs the author or new infrastructure)
1. Make both repositories public, choose a licence, tag a release and archive it with a DOI; merge the branch (P1.1, Mo-02, Mo-12).
2. Sessions on different machines or days; delay-based loss or a real link; native clients; Rust QUIC and MCP Streamable HTTP in the study; a reorder-buffer variant; a second model family for the agent task; the target venue's template.
