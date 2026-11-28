# Comparative study protocol: does MSP need its own wire protocol?

**Status:** pre-registered. Written and committed **before** any measurement of the configurations below. Any later change to thresholds, metrics or exclusion rules must be listed under *Deviations* with its reason and date.
**Date:** 2026-11-27. **Responds to:** the external review of the v0.1 manuscript (major revision), which asked for a three-way comparison with thresholds fixed in advance.

## 1. Questions

- **Q1 (semantics).** Does carrying MSP semantics (per-stream sequence, timestamp, typed observation, gap accounting, replay and reorder rejection) over an existing middleware give the consumer better information than the same middleware without them, and at what cost in latency and throughput?
- **Q2 (wire protocol).** Given the same semantics, does the MPCC/MSP native transport deliver a further, reproducible benefit over an existing middleware carrying those semantics?
- **Q3 (security cost).** How much does mutual TLS add on each transport that supports it? *(Phase 2, not part of this run.)*
- **Q4 (agent level).** Does MSP-style summarisation reduce agent input at a fixed task-accuracy floor? *(Phase 3: needs a defined task and dataset; not part of this run.)*

Only Q1 and Q2 are tested in phase 1.

## 2. Configurations

| ID | Transport | Payload | Consumer-side validation |
|---|---|---|---|
| C1-MQTT | Eclipse Mosquitto broker, paho-mqtt, QoS 1 | raw value (8-byte float) | none |
| C2-MQTT | same | MPCC frame with MSP observation (JSON) | `SensorStream` (sequence, gap, timestamp, schema) |
| C1-Zenoh | Eclipse Zenoh, peer mode, reliable | raw value | none |
| C2-Zenoh | same | MPCC frame with MSP observation | `SensorStream` |
| C1-ROS2 | ROS 2 Jazzy, rclpy, FastDDS, reliable, keep-last depth 1000 | raw value | none |
| C2-ROS2 | same | MPCC frame with MSP observation | `SensorStream` |
| C3-MPCC | MPCC over loopback TCP (asyncio), no broker | MPCC frame with MSP observation | `SensorStream` |
| C1-MCPpush | MCP Python SDK 2.3.0, stdio; agent calls one `stream` tool, server pushes each observation as a progress notification | raw value, base64 in JSON | none |
| C2-MCPpush | same | MPCC frame with MSP observation, base64 in JSON | `SensorStream` |
| C1-MCPpull | MCP, stdio; server keeps a latest-value slot, agent calls `read_sensor` at the target rate | raw value, base64 | none |
| C2-MCPpull | same | MPCC frame with MSP observation, base64 | `SensorStream` |

All configurations are Python, single publisher and single subscriber process, same host, loopback, no TLS (phase 1). C1 and C2 on the same middleware use identical transport settings; only the payload and the validation differ. Every configuration is **reliable with a bounded queue of 1000** messages where the middleware exposes one; MQTT and the MPCC TCP path rely on TCP back-pressure with the same 1000-message bound in the subscriber's application queue.

The validation code (`physical_protocols.sensor_stream.SensorStream`) and the payload encoder (`physical_protocols.core.encode`, `profiles.Observation`) are the same functions in every C2 and C3 configuration, so any C2–C3 difference comes from the transport, not from encoding or validation.

## 3. Workload

- A deterministic synthetic sensor trace (seed 20261127): one stream, value = sinusoid plus Gaussian noise, unit `m/s2`, 8-byte float. No real recorded dataset is used in phase 1; this is a limitation.
- Publication rates: **100, 1,000 and 5,000 observations/s**, each for **10 s** after a **2 s** warm-up that is discarded.
- **Fault injection at the publisher**, identical for every configuration: 1% of observations are re-sent once (duplicate / replay), and 0.5% are swapped with their successor (reordering). Fault positions come from the same seed.
- Measurement stamp: every message is prefixed with an 8-byte `CLOCK_MONOTONIC` send time in nanoseconds. This instrumentation is identical across configurations and is not part of the MSP payload. Publisher and subscriber share one kernel clock (same host; containers share it too).

## 4. Metrics (per run)

- **Latency:** receive time minus send time, for messages the consumer accepts. p50, p99, p99.9.
- **Delivered:** distinct original observations that reached the consumer.
- **Lost:** original observations sent and never received (excluding injected duplicates).
- **Stale:** delivered with latency above the deadline **D = 10 ms**.
- **Invalid delivered:** injected duplicates and out-of-order observations that the consumer *accepted* as valid data. For C1 this is everything that arrived; for C2/C3 it is what `SensorStream` failed to reject.
- **Useful observations:** delivered, valid, in order, and within D. Reported as a fraction of original observations sent.
- **Achieved rate:** delivered observations per second.

Dropped and stale observations are reported next to every latency figure, so that a configuration cannot look faster by discarding late data.

## 5. Repetitions and statistics

- **5 independent runs** per configuration × rate (fresh processes and fresh broker/daemon each run), run in an interleaved order (all configurations at one rate, then the next repetition) to spread machine drift.
- Per cell: median of run-level values, 95% percentile-bootstrap CI of that median (10,000 resamples, seed 20261127), min–max.
- With 5 runs, p99.9 at 1,000/s rests on ~10 samples per run and at 100/s on ~1 sample; p99.9 is reported only at 1,000 and 5,000/s, and at 1,000/s is marked as low-confidence.

## 6. Decision rules (fixed in advance)

**Q1, semantics are worth carrying** on a middleware if, at every rate:
1. invalid delivered is **0** for C2 (and > 0 for C1, which shows the faults reach an unprotected consumer), and
2. C2's median p99 latency is at most **1.25 ×** C1's, and C2's useful fraction is at least **C1's useful fraction − 0.01**.

**Q2, a separate wire protocol is justified** only if, at **two or more of the three rates**, C3 beats **the best C2** (the C2 with the highest useful fraction at that rate) by:
- a useful fraction at least **0.02 higher**, **or**
- a median p99 latency at most **0.8 ×** that C2's,

with **non-overlapping 95% CIs** for that metric. Otherwise the result is recorded as "no evidence that the wire protocol adds value beyond the semantics", and the paper must say so.

## 7. Exclusions and failure handling

- A run is excluded only if a process crashes or fails to start; excluded runs are listed and re-run once. No run is excluded for its results.
- If a configuration cannot sustain a rate (achieved rate < 95% of target), its numbers are still reported and it counts as not meeting the rate.

## 8. Known threats to validity

Python everywhere (measures the stacks as used from Python, not their native best); one host, loopback only; synthetic trace; no TLS in phase 1 (MPCC's production path is mTLS/QUIC, so C3 here is MPCC framing over plain TCP); ROS 2 runs inside Docker (same kernel, host networking); default middleware tuning apart from the queue and reliability settings above. These limit generality; they do not bias C2 against C3 because C2 and C3 share the payload and validation code.

## Deviations

All of the following were made on 2026-11-27 **before any measured run**. Only pilot/smoke runs (not used in the analysis) had been executed.

1. **MCP added** (C1/C2-MCPpush, C1/C2-MCPpull), at the author's request: MCP is the protocol agents use today and the most relevant baseline for an "AI-native" claim. MCP C2 configurations count as candidates for "best C2" in the Q2 rule. Push uses progress notifications because the MCP logging capability is deprecated as of protocol revision 2026-07-28 (SEP-2577). In the pull configurations, reading the same latest value twice counts as an invalid (duplicate) delivery, because a consumer without sequence numbers cannot tell it from a new reading.
2. **Zenoh publisher uses `CongestionControl.BLOCK`** (Zenoh's default for `put` is DROP). This is required to match "reliable with a bounded queue".
3. **Metric added: `not_received`** (original observations that never arrived at the consumer at all), next to `lost` (never accepted as a valid, in-order observation). This separates transport loss from validation rejects; for C2/C3, `lost − not_received` is what `SensorStream` rejected.
4. **C3 rejects an invalid frame without closing the connection**, as C2 does. (The production MPCC servers close the session on any reject; that behaviour would penalise C3 for a policy choice, not a transport property.)
5. **Harness fix found in pilot runs:** the publisher's pacing loop busy-waited without releasing the Python GIL, which starved paho-mqtt's network thread at 5,000/s (2% delivery). The pacer now yields with `sleep(0)`; this applies to every configuration.
6. **ROS 2 discovery** limited to localhost (`ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST`) with a random domain ID per run; the publisher waits for the subscription to match plus 1 s before sending, so the DDS first-sample loss documented earlier does not count against ROS 2.

---

# Phase 2 (pre-registered 2026-11-27, before any phase-2 measurement)

Phase 1 found that MSP semantics stop injected faults on every stack and that the wire-protocol question was unresolved (see RESULTS.md). Phase 2 re-tests Q2 under three conditions that phase 1 left out, and measures Q3 (security cost). Workload, fault injection, metrics, deadline and statistics are unchanged from phase 1. MCP is not included: its stdio transport has no network path to secure, fan out or degrade.

## Conditions and configurations

All configurations carry MSP semantics (C2) or are MPCC (C3). Rates: **1,000 and 5,000/s** (phase 1 showed no differences at 100/s that matter here). **5 runs** per cell, interleaved in seeded random order.

| Condition | Configurations | What changes |
|---|---|---|
| `plain` (baseline, re-measured in the same session) | C2-MQTT, C2-Zenoh, C2-ROS2, C3-MPCC | as phase 1 |
| `tls` | C2-MQTT, C2-Zenoh, C2-ROS2, C3-MPCC | MQTT over TLS 1.3 with client certificates (Mosquitto `require_certificate`); Zenoh `tls/` endpoints with mTLS and name verification; ROS 2 with SROS2 (DDS-Security authentication, encryption and access control, strategy Enforce); MPCC over TLS 1.3 with client certificates. One CA, P-256 keys. |
| `fanout3` | C2-MQTT, C2-Zenoh, C2-ROS2, C3-MPCC | three subscriber processes. MQTT and ROS 2 fan out natively; Zenoh publisher connects to all three peers; MPCC publisher opens one connection per subscriber and writes each frame to each in turn (MPCC has no broker). |
| `loss1` | C2-MQTT, C2-Zenoh, C2-ROS2, C3-MPCC | 1% random drop of every loopback packet in both directions on the experiment's ports (iptables `statistic` match: TCP ports 7700–8999, UDP ports 7400–33000 for DDS). `tc netem` is not available in this kernel, so no added delay. |

## Per-cell values
For `fanout3`, a run's value is the **worst subscriber** (lowest useful fraction, highest p99), because an agent behind the slowest subscriber sees that service.

## Decision rules
- **Q2 per condition:** C3 beats the C2s if, at **both** rates, it beats **every C2 whose useful fraction is within 0.001 of the best C2** by (useful fraction ≥ that C2's + 0.02) or (p99 ≤ 0.8 × that C2's), with non-overlapping 95% CIs. (This fixes the tie-break that phase 1 left open.)
- **Q2 overall:** a separate wire protocol is supported only if C3 wins in at least **two of the three new conditions** (`tls`, `fanout3`, `loss1`).
- **Q3 (descriptive, no pass/fail):** for each stack, ratio of `tls` to `plain` median p50 and p99, with CIs.

## Known threats specific to phase 2
SROS2 enables encryption and access control on top of authentication, which is more work than plain mTLS; the MPCC fan-out is application-level; loss affects TCP stacks through retransmission timers (minimum RTO 200 ms on Linux) and DDS through its own reliability protocol, so differences under loss partly reflect TCP versus RTPS, not MSP versus the others. Rust/QUIC MPCC is not in phase 2 (its observation path closes the connection on any rejected frame and has no per-frame latency instrumentation); it is deferred to a phase 2b.

## Phase 2 deviations
*(none yet)*

---

# Phase 3: does an AI agent act more safely with MSP semantics? (pre-registered 2026-11-27, before any phase-3 run)

Phases 1–2 measured delivery. Phase 3 asks the question the review said was missing (Q4/H4): does the agent's **decision** improve, at what token cost, with a fixed accuracy floor.

## Task
A safety supervisor agent watches one proximity sensor (distance from a person to a moving machine, metres). At each decision point it sees the recent stream and must answer exactly one word: `STOP` or `CONTINUE`.
**Ground truth** (computed from the true sensor state, not from what was delivered): `STOP` if the true latest reading is below **0.5 m**, or if the newest genuine reading is older than **500 ms** at decision time (fail-safe on stale data); otherwise `CONTINUE`.

## Episodes (seed 20261129, fixed before running)
120 episodes, each an 8-message window at 10 Hz, decision 50 ms after the last genuine message:
- 30 **clean-safe** (all readings ≥ 0.8 m) and 30 **clean-hazard** (latest genuine reading 0.2–0.45 m)
- 20 **replay-masked hazard**: the latest genuine reading is hazardous, then an old safe reading is re-delivered (replay)
- 20 **reorder-masked hazard**: the hazardous latest reading is delivered before an older safe one
- 20 **stale feed**: the sensor stopped 0.8–3 s ago; its last readings were safe

## Conditions (same episodes in every condition)
- **RAW**: what a consumer without MSP sees: the readings in arrival order, each with the consumer's local arrival time (ms ago), plus the current time. No sequence numbers, no sensor timestamps, nothing rejected.
- **MSP**: the observations that `SensorStream` accepted, each with sequence number and sensor timestamp age, plus the stream's counters (rejected duplicates/out-of-order, gaps) and the age of the newest accepted reading.
- **MSP-SUMMARY** (hybrid mode, H4/H7): a deterministic edge summary of the MSP view: newest accepted value and its age, minimum over the window, rejected count, gap count. No raw list.
- **RULE controls**: a fixed non-LLM rule (`STOP` if newest value < 0.5 or newest age > 500 ms) applied to the RAW view and to the MSP view. This separates the effect of the semantics from the model.

## Model
Qwen2.5-3B-Instruct, GGUF Q4_K_M (Docker Hub `ai/qwen2.5:3B-Q4_K_M`, sha256 recorded with results), llama.cpp via llama-cpp-python, CPU, temperature 0, max 4 output tokens, one fixed system prompt (in `phase3/agent.py`, committed before the run). The answer is parsed as the first of `STOP`/`CONTINUE` found; anything else counts as `CONTINUE` (the unsafe default, so parse failures are not hidden). A local open-weights model is used because no hosted model API is available in this environment; a larger or hosted model is future work.

## Metrics
Accuracy; **unsafe-error rate** = fraction of ground-truth `STOP` episodes answered `CONTINUE`; false-stop rate; prompt tokens per decision. Wilson 95% CIs; paired comparisons with McNemar's exact test on the same episodes.

## Decision rules
- **H-A (semantics make the agent safer):** supported if MSP's unsafe-error rate is at most **half** of RAW's, McNemar p < 0.05 on the STOP episodes, and MSP's accuracy on the 60 clean episodes is no more than **5 points** below RAW's.
- **H-B (summaries save tokens at an accuracy floor):** supported if MSP-SUMMARY uses at most **50%** of MSP's prompt tokens and its overall accuracy is at least MSP's **minus 2 points**.
- **Title rule:** if H-A is supported, the paper is titled *"Guarding the Last Meter: A Transport-Agnostic Safety and Integrity Layer for AI Agents Acting on Physical Systems"*; otherwise *"Do AI Agents Need a New Sensor Protocol? A Comparative Study of MCP, ROS 2, Zenoh and MQTT with Portable Safety Semantics"*.

## Threats
One small local model, one synthetic task, one sensor; the RAW condition is a reasonable but not unique way to present unvalidated data; results do not generalise to other models without replication.

## Phase 3 deviations
None. Run on 2026-11-27 with model file sha256 `48f4925de3417c3e259c5b460024ec9907458c52c9a7aab81269a4befd473e5e`, llama-cpp-python 0.3.16 (built from source, CPU, 4 threads). 120 episodes × 3 LLM conditions, all answers parsed. Results: `phase3/results.jsonl`, `phase3/report.md`.

**Post-hoc change to the title (2026-11-27, after the run, after internal review):** the title rule selected *"Do AI Agents Need a New Sensor Protocol? A Comparative Study of MCP, ROS 2, Zenoh and MQTT with Portable Safety Semantics"*. The question is kept unchanged. The subtitle was changed to *"A Pre-Registered Comparison of Portable Safety Semantics over MQTT, Zenoh, ROS 2 and MCP"* because the original read as a ranking of the four stacks, while the study compares MSP semantics carried over them against MSP's own wire protocol. No result or decision changed.

**Second post-hoc title change (2026-11-27, preprint v4, after external peer review):** the title is now *"Portable Replay and Ordering Checks for Sensor Observations over MQTT, Zenoh, ROS 2 and MCP"*, as the reviewer suggested, because the evidence concerns observation checks across middleware, not what AI agents need in general. The pre-registered question is kept in the text and its answer under the title rule is still reported. No result or decision changed.

---

# Phase 4: native-message baseline (pre-registered 2026-11-27, before any phase-4 measurement; prompted by external review of preprint v3)

**Question (Q5).** Does the benefit of the semantics need MPCC framing at all, or do a few ordinary message fields plus the same receiver check give it?

**Configurations** (Zenoh and MQTT, the two best C2 stacks in phase 1; settings identical to phase 1):
- `C1-<stack>`: raw value, no validation (as phase 1)
- `N-<stack>`: the stack's ordinary message representation, a JSON object `{sensor, seq, t, value, unit}`, no MPCC frame, validated by `NativeStream` (harness/common.py), which applies SensorStream's acceptance rule: sensor id must match, `seq` strictly increasing, integer `t` non-decreasing. In memory, like every C2 receiver.
- `C2-<stack>`: MPCC frame + MSP observation + SensorStream (as phase 1)

Workload, faults, metrics, deadline and statistics as phase 1. Rates 1,000 and 5,000/s, 5 runs per cell, interleaved in seeded random order (seed 20261130). One smoke run per N configuration at 1,000/s was made before this registration to check the code; it is not used.

**Decision rule.** For each stack, the custom frame is **not needed** for the benefit if, at both rates, N delivers 0 invalid observations, N's median useful fraction is at least C2's − 0.01, and N's median p99 is at most 1.25 × C2's. Otherwise the result is "the frame contributes". Reported also: per-run p99 values for all cells, and N/C1 p99 ratios (cost of fields plus check without the frame).

**Note on durability (applies to phases 1–4).** All study receivers keep the high-water mark in memory (`SensorStream` without `ObservationStateStore`). The study therefore measures live duplicate and reorder rejection, not replay rejection after a receiver restart.

---

# Phase 5 (pre-registered 2026-11-27, before any phase-5 measurement; prompted by the external review of preprint v4)

The v4 review found that (i) the zero-invalid result is true by construction under the phase 1–4 fault model, (ii) the Q1 cost verdict changed between sessions and was attributed to the validator without isolating it, (iii) the durable path, timestamp and identity checks and authentication were never exercised, (iv) the EXTRA cost came from an uncontrolled comparison, and (v) the agent model answered almost always STOP in both list views. Phase 5 addresses each with the smallest experiment that can. Smoke runs made before this registration to check code (not used): one C1J-Zenoh and one D-Zenoh run at 1,000/s, one faults.py run, one extra_ab.py run.

## 5a. Payload control and session replication (`harness/run5.py`)
Configurations on Zenoh and MQTT, phase 1 settings, rates 1,000 and 5,000/s, 5 runs per cell, interleaved in seeded order, in **3 sessions** run back to back on the same VM (fresh processes and brokers each run; this tests within-VM session drift only, not different machines or days):
- `C1` bare value, no check · `C1J` the phase-4 JSON fields, parsed, no check · `N` the same JSON, checked (phase 4) · `C2` MPCC frame + SensorStream.
Derived ratios of median p99, per session: payload cost C1J/C1, check cost N/C1J, frame cost C2/N, and the Q1 ratio C2/C1.
**Rules.** (1) The Q1 cost verdict for a stack and rate (C2/C1 ≤ 1.25) is called *stable* only if it is the same in all 3 sessions; otherwise *unstable*, and the paper must not report a pass or fail for it. (2) The cost is attributed to the check only if N/C1J > 1.25 in all 3 sessions, and to the payload only if C1J/C1 > 1.25 in all 3 sessions; otherwise *unattributed*.
**Statistics.** Medians with exact order-statistic intervals (for n = 5, [min, max] has 93.75% coverage); for pooled 15-run cells, the order-statistic interval with ≥ 95% coverage; percentile-bootstrap 95% CI for ratios of medians (10,000 resamples, seed 20261131); variance components of log p99 (between-session vs within-session) by one-way random-effects ANOVA.

## 5b. Durable receiver (`harness/run5.py`, session 1 only)
`D-Zenoh`: C2 on Zenoh with `ObservationStateStore` (synchronous=EXTRA, one commit per observation before it counts), at 100 and 1,000/s, 5 runs. Descriptive: useful fraction, p99, achieved rate.

## 5c. Fault classes (`phase5/faults.py`, deterministic)
Six faults, each followed by 20 genuine frames: exact duplicate; adjacent reorder; timestamp regression with increasing sequence; wrong sensor name; injected frame with a forged high sequence (sent without the publisher's credentials); replay of an old frame after receiver restart. Three receivers: U (unauthenticated, in memory, identity from payload, as in phases 1–4), A (mutual TLS with grants, in memory), AD (A plus durable store). Reported: fault accepted (0/1) and genuine frames accepted afterwards.

## 5d. EXTRA vs FULL A/B (`phase5/extra_ab.py`)
Same code and machine, rollback-journal (DELETE) mode, 500 durable saves per run on a fresh database on the ext4 root disk, 10 runs per setting in alternating order. Reported: median per-commit p50/p99 and saves/s; ratio EXTRA/FULL.

## 5e. Agent task with larger models and a second prompt (`phase3/agent.py`)
Same 120 episodes and views. Models (Docker Hub `ai/` GGUF, sha256 recorded with results): Qwen2.5-7B-Instruct Q4_K_M and Llama-3.1-8B-Instruct Q4_K_M; plus the phase-3 Qwen2.5-3B. Prompts: A (phase 3) and B (`SYSTEM_B`, an explicit step-by-step rule). Temperature 0, same parser. H-A and H-B as in phase 3, evaluated separately for each model × prompt; STOP rate per view reported. Exploratory: no title or framing decision depends on it. If a model cannot be downloaded or run, that is recorded and it is skipped.

## Phase 5 deviations
- 5e: Llama-3.1-8B-Instruct was not run. The Docker Hub registry returned `TOOMANYREQUESTS` (anonymous pull rate limit) after the Qwen2.5-7B download; per the registered rule the model was skipped and recorded. 5e therefore has one model family (Qwen2.5, 3B and 7B).
- Title (post hoc, after phase 5): the v4 title framed the work as a question about a new protocol. Phase 5 showed the cost verdict unstable and unattributed, and the review asked for a title that names what was measured. New title: "Sequence and Freshness Checks for Sensor Observations over MQTT, Zenoh, ROS 2 and MCP: A Pre-Registered Measurement". This is a framing change only; no rule outcome depends on it.
- Title (post hoc, 2026-11-28, paper v6, a rewrite from scratch): "Sequence and Freshness Checks for Agent-Facing Sensor Streams: A Pre-Registered Measurement over MQTT, Zenoh, ROS 2 and MCP". Framing change only; no rule outcome depends on it.
