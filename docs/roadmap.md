# Research and implementation roadmap — revised 2026-11-26

**Guiding decision:** Rust-first MPCC, established authenticated transports, domain-separated MSP/MRP profiles, measured SIMD/assembly only. See [ADR-R002](architecture-decision-2026-11-26.md).

| Milestone | Deliverable / exit gate | Status |
|---|---|---|
| R0 | Architecture, related-work novelty analysis and baseline matrix | Draft; ADR-R002 added |
| R1 | Implementation-aligned experimental MPCC wire spec, golden vectors, version policy | Partial; experimental header documented, no interoperability gate |
| R2 | Safe Rust codec and Python reference; differential tests, fuzzing, CI | Partial; code exists in implementation repo; Rust CI result unverified |
| R3 | Authenticated QUIC/TLS 1.3, identity and capability policy; Unix-socket local path | Not implemented |
| R4 | MSP schema/time/quality semantics, bounded queues and loss accounting | Partial latest-value prototype only |
| R5 | MRP command lifecycle, authorization, idempotency, deadlines, independent safety | Simulated action prototype only |
| R6 | Threat model, resource/fault injection, security regression suite | Not started |
| R7 | Fair ROS 2/DDS, Zenoh, MQTT and relevant MCP research baselines | Plan only; no measured results |
| R8 | Rust vs intrinsics vs assembly performance decision on x86-64/ARM64 | Plan only; no measured results |
| R9 | Optional ROS 2 adapter and hardware-in-loop validation | Not started |
| R10 | Independent replication, peer review, licensing and governance | Not started |

## Mandatory implementation sequence
1. Verify Rust/Python codec equivalence and CI, add malformed-frame and fuzz coverage.
2. Specify and implement secure transport and identity/capability authorization.
3. Establish bounded end-to-end flow control, reconnection and explicit delivery semantics.
4. Build robot command safety envelope and independent local safety review.
5. Benchmark fairly; add assembly only after profiling proves benefit.
6. Freeze interoperable specification only after conformance and independent review.

## Research integrity
Do not claim secure deployment, hardware safety, lower latency, higher throughput, or completed milestones without reproducible evidence. The research repository contains proposals and plans; the [implementation repository](https://github.com/IbrahimHilali/physical-protocols) contains experimental source.
