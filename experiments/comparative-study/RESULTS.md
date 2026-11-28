# Comparative study, phase 1: results (2026-11-27)

Pre-registered protocol: [PROTOCOL.md](PROTOCOL.md) (committed before measurement; deviations listed there). 165 runs (11 configurations × 3 rates × 5 repetitions), none failed or excluded. Raw results: `results/phase1/`. Analysis: `python3 analyze_study.py results/phase1 results/phase1-analysis` → [verdict.md](results/phase1-analysis/verdict.md), `summary.json`, figures, LaTeX table.

## Verdict against the pre-registered rules
- **Q1 (semantics worth carrying):** formally **FAIL** for MQTT, Zenoh, MCP push and MCP pull; **PASS** for ROS 2. The semantics removed every injected duplicate/reordered observation (C1: 14 / 153 / 707 invalid deliveries at 100 / 1,000 / 5,000 per s on every pub/sub stack; C2 and C3: 0 in all 90 runs) without lowering the useful fraction, but the Python validator's p99 cost at 5,000/s exceeded the 1.25× limit (MQTT 1.77×, Zenoh 1.43×, MCP push 1.97×). The ROS 2 pass rests on bimodal C1 runs at 5,000/s and should not be relied on.
- **Q2 (separate wire protocol justified):** literal rule **JUSTIFIED** (C3 p99 win at 1,000 and 5,000/s). **Post-hoc sensitivity (not pre-registered):** at 5,000/s MQTT and Zenoh tie for best C2; C3 does not beat Zenoh (p99 0.33 vs 0.42 ms, overlapping CIs). Requiring C3 to beat every tied C2 gives 1/3 rates → **not justified**. C3 is also feature-poorer (no broker, discovery or fan-out). Reading: **no robust evidence that the wire protocol adds value beyond the semantics.**

## Other findings
- C3 (MPCC over direct TCP) had the lowest p50 in every cell: 0.33 / 0.21 / 0.06 ms vs Zenoh 0.53 / 0.33 / 0.10 ms.
- MCP pull (agent polls a tool at the sensor rate): 50–55% useful at 1,000/s, under 6% at 5,000/s; raw-pull data age at p99 about 100–150 ms.
- MCP push (progress notifications inside one tool call): 98.7–99.6% useful up to 5,000/s, p99 2–4 ms (2–10× the pub/sub stacks).
- The MCP Python SDK 2.3.0 marks logging notifications deprecated as of protocol revision 2026-07-28 (SEP-2577), so push uses progress notifications.

## Next phases (specified, not run)
Phase 2: mutual TLS on every stack that supports it, Rust MPCC (QUIC), several subscribers, lossy link. Phase 3: an agent task with a fixed accuracy floor (Q4). Also: fix the ROS 2 bridge benchmark (see paper/arxiv/README.md) and move C2 validation to Rust to retest Q1's latency cost.

---

# Phase 2 (2026-11-27, 160 runs, 0 failures)

Full verdict: `results/phase2-analysis/verdict.md`; figure `fig-phase2.pdf`.

- **Q2: C3 wins in 0/3 new conditions (mTLS/SROS2, 3 subscribers, 1% loss) → a separate wire protocol is NOT supported.**
- Zero invalid deliveries in all 160 runs.
- Security cost (TLS vs plain): Zenoh ≈ ×1.0; MQTT and MPCC p99 ×1.33–1.41; SROS2 p50 ×1.4–1.5.
- 3 subscribers: ROS 2 at 5,000/s fell to 76% useful (p99 126 ms); others ≥ 98.9%.
- 1% loss: ROS 2 (RTPS/UDP) 99.4% / 94.7% useful; Zenoh 95% / 84%, MPCC 96% / 81%, MQTT 19% / 9%, TCP stacks p99 150–210 ms (retransmission timer).

# Phase 3 (2026-11-27, 120 episodes, Qwen2.5-3B-Instruct Q4_K_M, temperature 0)

Full report: `phase3/report.md`; raw answers `phase3/results.jsonl`.

- **H-A NOT supported**: unsafe errors RAW 4.4% → MSP 0.0%, but McNemar p = 0.12 and the model answered STOP to every MSP episode (clean accuracy 58.3% → 50.0%).
- **H-B NOT supported**: summary uses 41% of MSP's tokens but accuracy falls 43 points (model answers CONTINUE almost always).
- Rule controls: RULE-RAW 66.7% (wrong on all 40 replay/reorder episodes, all unsafe); RULE-MSP 100%.
- **Title rule → "Do AI Agents Need a New Sensor Protocol? A Comparative Study of MCP, ROS 2, Zenoh and MQTT with Portable Safety Semantics".**

# Phase 4 (2026-11-27, 60 runs, 0 failures): native-message baseline

Full verdict: `results/phase4-analysis/verdict.md`.
- **Zenoh and MQTT: the custom MPCC frame is NOT needed for the benefit.** Plain JSON fields + the same in-memory check: 0 invalid (C1: 765 / 3,535 per 5 runs), useful fraction equal to C2, median p99 0.81–0.99 × C2 (MQTT 1,000/s: 1.24 ×, just inside the 1.25 limit).
- All study receivers (phases 1–4) kept the high-water mark in memory: the study measures live rejection, not rejection after restart.

# Phase 5 (2026-11-27): session replication, payload control, threat classes, durable receiver, EXTRA A/B

Full verdict: `results/phase5-analysis/verdict.md`; per-session values `results/phase5-analysis/summary.json`.
- **Q1 is not a stable property of the stack.** C2/C1 median-p99 ratio per session: Zenoh 1,000/s 1.24 / 1.22 / 0.83 (stable pass); Zenoh 5,000/s 0.84 / 1.45 / 1.95 (unstable); MQTT 1,000/s 1.61 / 1.27 / 0.91 (unstable); MQTT 5,000/s 2.06 / 1.29 / 2.17 (stable fail). Between-session share of log-p99 variance 0–50%.
- **The cost is not attributable to the check** (N/C1J ≤ 1.25 in at least 2 of 3 sessions in every cell) **nor to the JSON payload** (C1J/C1 likewise). The only cost meeting the attribution rule: the frame (C2/N) on MQTT at 5,000/s, 1.72 / 1.31 / 1.31 (phase 4: 0.99), intervals include 1.
- Useful fraction 99.43–99.51% in every cell; 0 invalid for N and C2 in all runs; C1 2,295 (1,000/s) and 10,605 (5,000/s) invalid over 15 runs.
- **Threat classes** (`phase5/faults.json`): duplicate, reorder, timestamp regression and wrong sensor rejected by U, A and AD. Forged high sequence: accepted by U, which then rejected all 20 genuine frames; rejected by A and AD. Replay after restart: accepted by U and A, rejected only by AD.
- **Durable receiver D-Zenoh**: 100/s 99.6% useful, p99 1.16 ms; 1,000/s 0% useful (median latency 1.7 s backlog), 0 invalid.
- **EXTRA vs FULL** (`phase5/extra_ab.json`): 1,174 → 1,021 saves/s (×0.87); commit p50 775 → 929 µs (×1.20); p99 1,884 → 2,073 µs.
- **Agent task (5e, exploratory)** — reports `phase3/p5-<model>-<prompt>-report.md`. Accuracy RAW / MSP / summary; H-A; H-B:
  - 3B, prompt A (phase 3): 75.8 / 75.0 / 31.7%; no; no.
  - 3B, prompt B: 56.7 / 70.8 / 36.7%; criteria met (p = 2e-6) but STOP on 115/120 MSP episodes incl. all 30 clean-safe → not counted as evidence; no.
  - 7B, prompt A: 51.7 / 83.3 / 85.8%; **yes** (p = 7e-12, clean 100% both views); **yes** (41% tokens, +2.5 pts).
  - 7B, prompt B: 50.0 / 82.5 / 32.5%; **yes** (p = 4e-11); no (−50 pts).
  - 7B on RAW acts on the last arrival (replay+reorder 2/40 and 0/40 correct), on MSP 40/40; stale 0/20 in both list views with both prompts. Llama-3.1-8B skipped (registry rate limit).
