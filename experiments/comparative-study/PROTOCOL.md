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

*(none yet)*
