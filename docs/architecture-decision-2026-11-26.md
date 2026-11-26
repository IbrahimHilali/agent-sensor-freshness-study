# ADR-R002: Implementation-aligned architecture (2026-11-26)

**Status:** Accepted as research direction; security and performance properties unverified.

## Decision
Use **Rust** as the production-oriented MPCC core and primary implementation language, with safe Rust by default. Python remains a reference/prototyping SDK. The CPU ultimately executes compiled native machine code; handwritten assembly is *not* the default. Add architecture-specific SIMD/intrinsics or assembly only after a controlled benchmark demonstrates a meaningful improvement without correctness or security regression.

### Layered architecture
1. **MPCC:** minimal domain-neutral framing, stream lifecycle, negotiated limits, capability identities and transport abstraction. Reuse existing transports and cryptography.
2. **MSP:** typed observations, explicit time domains, provenance/units, latest-value and bounded-reliable subscriptions, gap detection, quality semantics.
3. **MRP:** typed high-level action intents, explicit authorization, idempotency keys, deadlines, cancellation and safety envelopes. Safety-critical real-time loops and E-stop remain local and independent.
4. **Adapters:** optional ROS 2 integration. **MCP is outside the ecosystem** and is not a runtime dependency or bridge target.

### Transport choices
- **Remote:** QUIC with TLS 1.3 and peer identity validation is the primary *candidate*, not yet implemented. Evaluate mature Rust QUIC stacks and verify mutual authentication support, datagram/stream semantics, resumption, key rotation, and replay behavior. QUIC is not hard real-time.
- **Local:** Unix domain sockets for portability; shared-memory transport only with explicit synchronization, ownership, isolation and crash recovery.
- **Constrained embedded:** Rust `no_std` where feasible; use established transport/security stacks suited to platform resources. Do not claim QUIC is appropriate for every microcontroller.

### Security controls
Mutual device/workload authentication, authenticated encryption, per-stream/per-action capability authorization, key lifecycle, replay/duplicate handling, command deadlines, audit integrity, resource quotas, and explicit fail-closed behavior. Robot authorization does not replace physical safety interlocks. No raw model output directly actuates hardware.

### Performance policy
Establish optimized Rust baseline, profile allocations/copies/cache/transport overhead and p50/p95/p99/p99.9. Test x86-64 and ARM64 first; RISC-V as hardware/toolchains permit. Compare Rust, intrinsics and assembly using identical correctness suites. Optimize only measured bottlenecks. No superiority claim without reproducible evidence.

### Current implementation and spec divergence
Implementation repository: https://github.com/IbrahimHilali/physical-protocols

The **implemented experimental MPCC v0.1** header is 22 bytes: `MPCC` magic, version u8, kind u8, stream u32, sequence u64, payload length u32. The earlier MSP research sketch used `MSP1`, a longer header, schema ID, timestamp and TLVs. **They are not wire compatible.** Treat the earlier MSP1 frame as a superseded exploratory candidate, *not* as a description of running code. MSP metadata currently lives in a JSON example payload; it is not yet a normative binary MSP profile.

### Decision gates
Do not freeze a standard until transport/security threat model, conformance vectors, fuzzing, cross-language interoperability, bounded-resource tests and fair comparison with ROS 2/DDS, Zenoh, MQTT, and relevant MCP use cases have been completed.
