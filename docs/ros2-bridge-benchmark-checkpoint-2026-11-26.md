# ROS 2 bridge and benchmark checkpoint — 2026-11-26

Implementation: [physical-protocols](https://github.com/IbrahimHilali/physical-protocols) branch `claude/project-thread-1ys5gw` (`docs/ros2-bridge.md`, `docs/benchmarks/README.md`).

## Delivered
- **ROS 2 bridge (R9, partial).** Verified MSP observations are republished on configured ROS 2 topics only after grant, sequence/timestamp and persistence checks. Commands published on a ROS 2 topic pass a bridge allowlist, deadline and queue bounds, are re-serialized and forwarded to the authenticated MRP lifecycle with the bridge's certificate. Status changes are published back.
- **Reproducible benchmark suite (R7/R8 internal baselines).** Rust codec, Rust QUIC/mTLS, Python mTLS, durable ledger and bridge overhead; one command (`scripts/bench.sh`).

## Evidence (loopback, shared 4-vCPU x86-64 VM)
| Measurement | Result |
|---|---|
| Rust codec, frame ≤ 1 KiB | 11–37 ns encode/decode |
| Python codec, frame ≤ 1 KiB | 0.3–0.9 µs |
| Durable ledger submit (both languages) | ≈ 1.0 ms (fsync) |
| Ledger status, advancing clock | ≈ 0.9 ms before; ≈ 14 µs after persisting the clock mark only with state changes |
| MRP status round trip, QUIC / mTLS | 1.19 / 1.20 ms p50 before; 0.33 / 0.20 ms after |
| Plain TCP echo floor (Python) | 24 µs p50 |
| QUIC observations | 38 /s with one frame per stream; 12,598 /s (memory) and 1,054 /s (durable) with up to 256 frames per stream |
| Python mTLS observations (1 per connection) | 309 /s memory, 219 /s durable |
| Bridge: observation to topic / command to status | 3.9 µs / 0.20 ms p50 |

## Research consequences
- **R8:** codec cost is negligible next to storage and transport; SIMD/assembly is not justified on current evidence (x86-64 only; ARM64 unmeasured).
- **R4/R3 (applied):** MSP over QUIC now batches up to 256 frames per stream with one open stream at a time; ordering, sequence and replay checks are per frame as before. Throughput is now bound by per-observation durable writes.
- **R5/R6 (applied):** the rollback high-water mark is persisted atomically with every state change and checked in process for reads. Every persisted state is covered by a mark at least as new as the time it used, so restart rollback protection is unchanged; reads no longer fsync.
- **Open:** fsync per submit and per durable observation (group commit would need a replay-model decision); Python mTLS sends one observation per connection.

## Evidence boundary
*Superseded for ROS 2 on 2026-11-27: see the [real ROS 2 checkpoint](ros2-real-integration-checkpoint-2026-11-27.md).* ROS 2 was not installable in the verification container: the bridge was tested against an in-memory graph and a mocked `rclpy`, with real mTLS endpoints. No real ROS 2/DDS, SROS2, Zenoh or MQTT measurement, no hardware, no concurrency or lossy-link tests. `scripts/release-check.sh` passed locally (144 Python tests, all Rust tests, clippy, release builds, 3x network repeat, benchmark smoke run). Hosted CI is blocked by account billing.
