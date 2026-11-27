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
