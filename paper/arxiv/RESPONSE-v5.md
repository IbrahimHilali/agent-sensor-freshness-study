# Response to the review of version 4

This note answers the review of preprint v4 (`peer-review-v4.md`) point by point, following its revision roadmap (Section 18). Version 5 adds a fifth pre-registered phase. Its plan is in `experiments/comparative-study/PROTOCOL.md` (commit `a9d1eb4`, made before any phase-5 measurement), and its deviations are logged there.

## Summary of changes

- **New title:** *Sequence and Freshness Checks for Sensor Observations over MQTT, Zenoh, ROS 2 and MCP: A Pre-Registered Measurement*. It names what was measured and drops the protocol question from the title (the change is logged as post hoc in PROTOCOL.md).
- **Restructured** along the outline in Section 19: Introduction, Related work (with a positioning table), Threat model and checks, Study design, Results, Agent experiment (exploratory), Durability case study, Limitations, Conclusion. MPCC, MRP, keys, the supervisor, the ROS 2 bridge, testing, microbenchmarks, the security review and run-level values moved to appendices A to E.
- **Phase 5 (new data):** C1J payload control and three-session replication (120 runs), a durable receiver (10 runs), a threat-class fault test (U / A / AD receivers), a controlled FULL-versus-EXTRA A/B (20 runs), and the agent task with a 7B model and a second prompt.
- **Abstract** rewritten at 200 words: question, setting, three findings, two caveats.

## Priority 1: scientific correctness

| # | Item | What we did |
|---|---|---|
| P1.1 | Repositories private (Mo-02, Mo-12) | **Not done: needs the author.** The Availability statement now says plainly that both repositories are private and unlicensed at the time of writing, and will be made public under an open licence with a DOI-archived tagged release before submission for peer review. Introduction no longer says "public". |
| P1.2 | Q1 cost claim (M-02) | The "Python validator" attribution is removed. New Table (Q1 ratio in five sessions: phase 1, phase 4, phase 5 s1–s3). Under the pre-registered stability rule the verdict is stable in 2 of 4 stack–rate cells (Zenoh 1,000/s pass, MQTT 5,000/s fail) and unstable in 2; the cost is not attributable to the check or to the JSON payload. |
| P1.3 | Tautology (M-01) | Section "Validity" now says the zero-invalid result is expected by construction and confirms implementation and harness; it reports that no stack produced a duplicate or reordering of its own (checked receivers never rejected more than the injected count). The metric definitions state that ground truth uses the same ordering rule. |
| P1.4 | Factual slips (Mo-01, Mo-03, Mi-01–03) | L1 (MCP pull excluded from "accepted all"), L10 (33 to 158 per run), L13 (150 to 213 ms), L16 (1.7 ms gap, of which ~1.3 ms is the durable write), L17 (184/s relabelled "Python mTLS observations via the ROS 2 bridge, durable"). |
| P1.5 | Agent overreach (M-05) | STOP rate per view added; "supports" replaced by "consistent with"; the agent section is labelled exploratory and secondary. See P2.6. |

## Priority 2: evidence and methodology

| # | Item | What we did |
|---|---|---|
| P2.1 | Payload/check confound | Done. C1J (same JSON as N, parsed, no check) on Zenoh and MQTT at 1,000 and 5,000/s. Ratios C1J/C1 (payload), N/C1J (check), C2/N (frame) per session with bootstrap CIs. |
| P2.2 | Session instability | Done within one VM: three sessions back to back, variance components of log p99 (between-session share 0–50%). **Not done:** different machines or days (stated as a limitation). |
| P2.3 | Narrow fault model | Done. Six faults (duplicate, reorder, timestamp regression with rising sequence, wrong sensor, forged high sequence, replay after restart) against U, A (mTLS + grants) and AD (A + durable). Forged sequence: U accepted it and then rejected all 20 genuine frames (denial of service); A and AD refused it. Restart replay: accepted by U and A, rejected only by AD. |
| P2.4 | Durable path untested | Done. D-Zenoh: 100/s 99.6% useful, p99 1.16 ms; 1,000/s 0% useful (1.7 s backlog), 0 invalid. |
| P2.5 | EXTRA cost (Mo-06) | Done. Same code and machine, 10 runs each, alternating: 1,174 → 1,021 saves/s (×0.87), commit p50 775 → 929 µs. |
| P2.6 | Agent experiment | Partly done. Qwen2.5-7B added and a second prompt (B, step by step) for 3B and 7B; Llama-3.1-8B skipped (registry rate limit), no hosted model. STOP rate per view reported. 7B: correct on all 60 clean episodes in both list views; on RAW wrong on 38/40 (A) and 40/40 (B) replay/reorder episodes, on MSP right on all 40; H-A met with both prompts (McNemar p < 1e-10). It still continued on all 20 stale episodes in both list views. 3B: response bias in every view; H-A met with prompt B only because it stopped on 115/120 MSP episodes, which we do not count as evidence. H-B met only for 7B with prompt A; the summary fell to 32.5% with prompt B. The MSP view changes several things at once, so the gain is not attributed to the check alone; wording is "consistent with". |
| P2.7 | Statistics (M-03) | Order-statistic intervals for medians (n=5: [min, max], 93.75%; n=15: 4th–12th, 96.5%), bootstrap CIs for ratios, variance components. The text states that "meets the margin" means "not shown to be worse". A one-sided ratio CI for the phase-4 comparison was not added; phase 5's ratio CIs cover the same comparison (C2/N). |

## Priority 3: conceptual and structural

| # | Item | What we did |
|---|---|---|
| P3.1 | Scope sprawl (M-04) | Done (see restructure above). |
| P3.2 | Positioning (M-06) | Done. New related-work paragraphs on IPsec ESP, DTLS 1.2/1.3, SRTP, SPINS, AUTOSAR SecOC, OPC UA PubSub, DDS-Security; age of information; Liang et al. on Zenoh/MQTT/Kafka/DDS; MCP security (Radosevich and Halloran). Positioning table. Bibliographic details were checked against the sources. LLM runtime-monitor ("shield") literature was not added. |
| P3.3 | Threat model (M-08) | Done. Section 3 separates accidental duplication/reordering, adversarial injection, and restart replay, and says which receivers address which. |
| P3.4 | Definitions | Done. Formal acceptance predicate; invalid, not received, useful and latency defined, with nearest-rank percentiles (Mi-09). |

## Priority 4: writing

- P4.1 abstract: done (200 words).
- P4.2 wording: L1–L20 applied, including "simulated power-loss injection" (L4), L5 (two implementations held to one byte format by shared fixtures, differential tests and fuzzing), L7, L9, L11, L12, L14, L15, L18–L20; "deliberately boring" removed; "honest" removed.
- P4.3 terminology: "MSP prototype" for the system, "MSP" for the observation profile; "Invalid" column units stated in each caption (Mi-04).
- Figure 1 caption now notes that the study's receivers kept state in memory (Mi-06).

## Priority 5: publication preparation

- P5.1: MCP cited as the 2026-07-28 revision with SEP-2577 (Mo-08).
- P5.2: Figure 4 replaced by a loss-on-log-axis plot (100 − useful); STOP-rate column added.
- P5.3: Availability, conflicts/funding and AI-use statements present. DOI and licence pending (P1.1).
- P5.4: not done; the target venue is not chosen.
- P5.5: review-history narrative removed from the main text.

## Other items

- Mo-04 (tie-breaks at 100/s and 1,000/s): the delivery-path paragraph now says ties occurred at all three rates.
- Mo-05 (N vs C2 validation): the framing text says C2 differs from N in its framing, its strict schema validation and its larger payload, so the residual cost is assigned to the validator path as a whole, not to sequence checking.
- Mo-07 (security ratios): presented as within-session descriptions; the SROS2 p99 ratio of 0.50 is called noise.
- M-07 (loss): scoped to random loopback loss; MQTT mechanism hedged as unverified. **Not done:** netem or a real link (the kernel lacks netem).
- Mo-10 (reject-don't-reorder loses ~0.5% by design): stated in Figure 3's caption; **a bounded reorder-buffer variant was not evaluated.**

## Not done, and why

1. Public repositories, licence, DOI (P1.1, Mo-12): require the author's decision.
2. Sessions on different machines or days (P2.2): one VM was available.
3. Delay-based loss (netem) or a real link (M-07): kernel lacks netem.
4. Rust QUIC MPCC in the study; Streamable HTTP for MCP: not measured.
5. Reorder-buffer variant (Mo-10).
6. A second model family and a hosted model (P2.6): Llama-3.1-8B download hit the Docker Hub rate limit; hosted models were not used.
7. Venue template (P5.4).
