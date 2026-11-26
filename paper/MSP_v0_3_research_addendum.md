# MSP Research Addendum v0.3: From a custom wire protocol to AI-native sensor semantics
2026-11-26 · Research proposal · No empirical claims

## Revised thesis
The value of MSP is an AI-facing contract for typed, temporally meaningful, provenance-aware sensor observations with bounded resources, security policy, and optional adaptive perception. Binary encoding is an implementation choice rather than the central scientific novelty.

## Debate and conclusion
**Transport:** Custom UDP reliability can be tuned but duplicates established protocols and increases security risk. Start with existing transports (local shared memory and authenticated QUIC as candidates) behind a common semantic interface. Evaluate serial and industrial buses as adapters. Do not assume QUIC is best for hard real-time control.

**Runtime:** Rust offers memory-safety tooling and efficient async support, but does not itself guarantee real-time behavior or universal superiority over C/C++. Assembly/SIMD only after measured hotspots. A Python reference codec remains useful for fixtures and interoperability.

**Perception:** Raw mode preserves observations; event mode filters by specified predicates; hybrid mode offers prioritized events and bounded raw data. Adaptive filtering must report missed events, inference error, latency and reproducibility metadata. Do not silently discard safety-critical observations.

**Robotics:** MRP should initially be a semantic profile and ROS 2 bridge. ROS 2 remains responsible for its native services, transforms and real-time control infrastructure. Separate command authorization and physical safety interlocks from the LLM.

**Security:** Device identity, mutually authenticated remote sessions, capability-scoped streams, replay resistance, bounded resource consumption and auditability. Define threat models for compromised adapters, spoofed observations, clock manipulation and unsafe actions.

## New falsifiable hypotheses
H6: An MSP semantic profile on an existing optimized transport may match or outperform a bespoke MSP transport in total engineering cost while satisfying the same sensor task requirements.
H7: Hybrid observation reduces agent input volume at a prespecified task-accuracy floor compared with unfiltered raw observations.
H8: Bounded backpressure reduces p99 staleness under overload at the cost of explicitly reported sample loss.

## Required experimental additions
Factorial experiments: transport × encoding × QoS × observation mode × device class. Compare raw event throughput, end-to-end task accuracy, energy, p99 latency, drops and engineering integration effort. Register workload configurations before measurements and publish negative findings. Include bridge and policy overhead separately.

## Publication limitations
This is a design argument, not a peer-reviewed experimental finding. The physical implementation repository has not yet been verified here; implementation synchronization is pending its identification.

See `docs/architecture-decision-record-0002.md` and `experiments/v0_3_evaluation_matrix.md`.
