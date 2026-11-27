# Response to the peer review of preprint v3

Manuscript: *Portable Replay and Ordering Checks for Sensor Observations over MQTT, Zenoh, ROS 2 and MCP* (preprint v4, 27 November 2026; v3 was titled *Do AI Agents Need a New Sensor Protocol?*).

We thank the reviewer. Each point was checked against the raw results and the code before we changed anything. We accepted every scientific point. We also ran the extra evaluation the reviewer proposed, after pre-registering it.

## Title
**Accepted.** The new title is the one the reviewer suggested. The pre-registered title rule chose v3's question; this change, and the earlier subtitle change, are logged as post-hoc deviations in `PROTOCOL.md`. The paper still states the original question and how the rule answered it.

## 1. Phase 1 arithmetic and the verdict trail
**Correct; fixed.** Unrounded values: C3 p99 0.329 ms, Zenoh 0.423 ms, ratio **0.778**, so the ratio criterion was met. The rule failed only because the 95% CIs overlap ([0.29, 0.54] and [0.36, 0.63] ms). The text now says this. The abstract now gives the whole verdict trail: the literal phase 1 rule favoured C3, a post-hoc tie treatment reversed it, and the tie rule fixed in advance for phase 2 gave C3 zero wins.

## 2. What the high-rate comparison guaranteed
**Correct, and the most important point.** We checked the code: every study receiver uses `SensorStream` in memory, without `ObservationStateStore`. The study therefore measures live rejection, not rejection after a restart. This is now stated in the abstract, in the introduction (before the results), in the MSP design section (next to the durable rates, 719/s Rust and 184/s Python), in a new limitation, and in `PROTOCOL.md`.

## 3. What the transport comparison isolates
**Accepted.** The text now says:
- C1 vs C2 changes payload and validation together, so the cost it measures is combined.
- C2 vs C3 holds framing and validation constant and changes the delivery path, so it cannot test whether the frame is needed.
- MCP was tested over stdio only. The pull result is now labelled "latest-value polling over stdio at 5,000/s", and Streamable HTTP is noted as untested.

**Native-message baseline: run (phase 4, pre-registered in commit `b363dda` before any measurement).** On Zenoh and MQTT, the configuration N carries plain JSON fields `{sensor, seq, t, value, unit}` with no MPCC frame. It uses the same acceptance rule as the shared validator, also in memory. It ran next to C1 and C2 with the same trace, faults, rates and interleaving: 60 runs, none failed.

Result: **the custom frame was not needed for the benefit on either stack.**
- N delivered 0 invalid observations, while C1 accepted 765 and 3,535 over five runs at the two rates.
- N's useful fraction was the same as C2's.
- N's median p99 was 0.81 to 0.99 × C2's in three cells. In the fourth (MQTT, 1,000/s) it was 1.24 ×, just inside the 1.25 limit, with overlapping CIs.

Per-run p99 values are in the new Table 4.

## 4. Agent experiment
**Correct; fixed.**
- The text now states that answering always-STOP gives exactly 75%.
- It gives both reasons H-A failed: McNemar p = 0.125 (4 discordant pairs, all favouring MSP), and clean accuracy falling from 35/60 to 30/60 (−8.3 points, more than the 5 points allowed).
- It notes that the summary condition changed wording, content, layout and length together, so the cause of the reversal cannot be identified.
- Your wording for the model's behaviour is adopted.

## 5. Engineering claims
- **Exactly-once:** removed. The ledger is now described as durable duplicate suppression at command admission. The text says physical execution is not exactly-once: an interrupted command has an unknown outcome, and stops may be repeated.
- **SQLite:** the stores use the default `journal_mode=DELETE` (checked in code). We now state the simulator's durability model (a write is durable only after its file is synced; unsynced writes may survive in any subset and tear at 512-byte sectors; directory operations are durable only after a directory sync). We also state that EXTRA adds the directory sync after the journal is unlinked. FULL's behaviour is documented by SQLite. The paper's contribution is the consequence of that behaviour for replay protection in this system.
- **Emergency stop:** the universal "removes motion power" claim is replaced. The paper now assumes an external emergency-stop function and leaves the choice between immediate power removal and a controlled stop to the machine-specific risk assessment (ISO 13850, IEC 60204-1). The statement that the prototype has no performance level or SIL is kept.
- **"Nothing can block"** is replaced by "an authorised stop reaches the supervisor before any command-ledger check". The "useful fraction did not drop" sentence is replaced with your wording, including the MCP pull 55.32% → 50.64% drop.

## Structure
- The question and the C1/C2/C3/N configurations now come straight after the conveyor example in the introduction.
- Contributions are cut from seven to three: the profile, the study, and the failure analysis.
- The internal-review inventory and the codec/batching measurements moved to appendices. The power-loss example stays in the main text.

## Transparency
- New Appendix C lists every run behind the cells that decided Q1 at 5,000/s and each phase 2 condition, including ROS 2 at 5,000/s.
- The Availability section lists the commit for each phase's plan, amendments and results. It also states that commit times are not independently attested, and that we will deposit a DOI snapshot before submission.

## Not done
- Zenodo/OSF deposit: needs the author's account.
- A durable-receiver comparison and a test of MCP over Streamable HTTP: listed as future work.
