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
| Ledger status, advancing clock | ≈ 0.9 ms (clock high-water persisted on every read) |
| MRP status round trip, QUIC / mTLS | 1.19 / 1.20 ms p50 |
| Plain TCP echo floor (Python) | 24 µs p50 |
| QUIC observations (1 stream credit, 1 frame per stream) | 38 /s; ≈ 338 /s with 8 streams (experiment, not committed) |
| Python mTLS observations (1 per connection) | 309 /s memory, 219 /s durable |
| Bridge: observation to topic / command to status | 3.8 µs / 1.36 ms p50 |

## Research consequences
- **R8:** codec cost is negligible next to storage and transport; SIMD/assembly is not justified on current evidence (x86-64 only; ARM64 unmeasured).
- **R4/R3:** MSP over QUIC needs a stream-usage or credit design (multiple frames per stream, or bounded extra credit); the current profile caps throughput by ACK delay, not CPU.
- **R5/R6:** persisting the rollback high-water on every read makes reads as expensive as writes; any coarser scheme must be argued against the rollback threat model.

## Evidence boundary
ROS 2 was not installable in the verification container: the bridge was tested against an in-memory graph and a mocked `rclpy`, with real mTLS endpoints. No real ROS 2/DDS, SROS2, Zenoh or MQTT measurement, no hardware, no concurrency or lossy-link tests. `scripts/release-check.sh` passed locally (141 Python tests, all Rust tests, clippy, release builds, 3x network repeat, benchmark smoke run). Hosted CI is blocked by account billing.
