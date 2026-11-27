# Research and implementation roadmap — revised 2026-11-27

**Guiding decision:** Rust-first MPCC, established authenticated transports, domain-separated MSP/MRP profiles, measured SIMD/assembly only. See [ADR-R002](architecture-decision-2026-11-26.md).

| Milestone | Deliverable / exit gate | Status |
|---|---|---|
| R0 | Architecture, related-work novelty analysis and baseline matrix | Draft; ADR-R002 added |
| R1 | Implementation-aligned experimental MPCC wire spec, golden vectors, version policy | Partial; golden vectors and MRP envelope conformance fixtures pass in both languages; version policy open |
| R2 | Safe Rust codec and Python reference; differential tests, fuzzing, CI | Verified locally: differential tests, seeded mutation fuzzing and coverage-guided fuzzing (cargo-fuzz, atheris, Hypothesis; corpora replayed through both languages) agree; hosted CI blocked by account billing |
| R3 | Authenticated QUIC/TLS 1.3, identity and capability policy; Unix-socket local path | QUIC/TLS 1.3 with mTLS, certificate-bound grants, durable revocation, X.509 CRLs and zero-downtime key rotation verified locally in Python and Rust ([checkpoint](key-rotation-revocation-checkpoint.md)); opt-in non-loopback QUIC (CIDR allowlist, Retry validation) tested on a real host address; Unix sockets with kernel peer-credential auth in Python and Rust, Python↔Rust interop verified ([checkpoint](transport-completeness-checkpoint-2026-11-26.md)); OCSP and multi-host testing open |
| R4 | MSP schema/time/quality semantics, bounded queues and loss accounting | Partial: strict schema, gap accounting and durable sequence/timestamp high-water over mTLS and QUIC; quality and flow control open |
| R5 | MRP command lifecycle, authorization, idempotency, deadlines, independent safety | Durable simulated lifecycle (submit/status/cancel, restart recovery) over mTLS and QUIC verified locally; software safety supervisor (latched e-stop ahead of the ledger, envelope, watchdog, interlocks, device abstraction) verified on a simulated actuator only; real-hardware validation and independent safety review open |
| R6 | Threat model, resource/fault injection, security regression suite | Partial: negative TLS/QUIC suite, corruption and rollback tests, coverage-guided and differential fuzzing, power-loss and process-crash injection on every durable store ([checkpoint](fault-injection-checkpoint-2026-11-26.md)); internal security review with 9 findings fixed or mitigated ([review](security/internal-security-review-2026-11-27.md)); resource exhaustion under load and independent review open |
| R7 | Fair ROS 2/DDS, Zenoh, MQTT and relevant MCP research baselines | First internal baselines measured (codec, parsers, durable ledger, loopback mTLS/QUIC, ROS 2 bridge overhead); no ROS 2/DDS, Zenoh or MQTT comparison yet. See [benchmark checkpoint](ros2-bridge-benchmark-checkpoint-2026-11-26.md) |
| R8 | Rust vs intrinsics vs assembly performance decision on x86-64/ARM64 | Safe-Rust codec measured on x86-64 only. Codec is not the bottleneck (durable SQLite writes dominate after QUIC MSP batching and write-only clock persistence), so no SIMD/assembly is justified now; ARM64 not measured |
| R9 | Optional ROS 2 adapter and hardware-in-loop validation | ROS 2 bridge implemented (MSP to topics, topic commands to authenticated MRP) and verified locally against real ROS 2 Jazzy and Humble (rclpy, FastDDS, bridge as its own process); a SIGTERM shutdown bug was found and fixed ([checkpoint](ros2-real-integration-checkpoint-2026-11-27.md)); SROS2, other RMWs and hardware-in-loop not done |
| R10 | Independent replication, peer review, licensing and governance | External security review scoped and ready to send ([scoping package](security/external-review-scoping-package.md)); not yet engaged |

## Mandatory implementation sequence
1. Verify Rust/Python codec equivalence and CI, add malformed-frame and fuzz coverage.
2. Specify and implement secure transport and identity/capability authorization.
3. Establish bounded end-to-end flow control, reconnection and explicit delivery semantics.
4. Build robot command safety envelope and independent local safety review.
5. Benchmark fairly; add assembly only after profiling proves benefit.
6. Freeze interoperable specification only after conformance and independent review.

## Research integrity
Do not claim secure deployment, hardware safety, lower latency, higher throughput, or completed milestones without reproducible evidence. The research repository contains proposals and plans; the [implementation repository](https://github.com/IbrahimHilali/physical-protocols) contains experimental source.

## Safety supervisor checkpoint — 2026-11-27

- Implementation: `physical_protocols/safety.py`, `hardware.py`, `supervised_server.py` in the [implementation repository](https://github.com/IbrahimHilali/physical-protocols), with 31 simulated-device tests (envelope, e-stop races, watchdog, frozen feedback, following error, interlocks, failed/unverified stops).
- Evidence: local CI gates pass (`scripts/verify-ci.sh`); hosted CI blocked by billing.
- **Not claimed:** hardware safety, certified safety function (ISO 13849 / IEC 61508), real-time behaviour. The software layer requires a hardwired e-stop circuit and drive-level watchdog.
- Open: the 13-item real-hardware checklist in `docs/safety/hardware-safety-supervisor.md` (stop time/distance, drive watchdog, interlock wiring, power-loss restart, risk assessment, independent review); Rust/QUIC stop routing; ROS 2 `ros2_control` adapter.
