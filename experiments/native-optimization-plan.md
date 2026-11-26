# Native performance and security evaluation plan

## Questions
H1: Optimized safe Rust meets throughput/latency needs without handwritten assembly for representative workloads.
H2: Architecture-specific SIMD/intrinsics or assembly provides measurable benefit only for identified CPU-bound hot paths.
H3: Authenticated QUIC adds quantifiable CPU, memory and latency overhead versus local Unix sockets and plaintext *loopback-only* baselines.

## Test matrix
- CPUs: x86-64 and ARM64 initially; RISC-V when accessible.
- Rust: release builds, pinned compiler version and flags; baseline safe Rust, intrinsics, then assembly where justified.
- Transport: loopback TCP prototype, Unix sockets, QUIC/TLS 1.3 with documented peer authentication.
- Workloads: 32 B, 256 B, 4 KiB, 64 KiB observations; burst, sustained streams, slow subscribers, disconnect/reconnect; 1/10/100 streams where feasible.
- Security: invalid certificate/identity, unauthorized capability, replay/duplicate command, oversized frame, malformed input, key rotation, cancellation and deadline expiration.

## Measurement
p50/p95/p99/p99.9, CPU, RSS, allocations, wire bytes, dropped/stale samples, time to reconnect, and worst observed queue residence. Publish raw traces, clock assumptions, CPU frequency/governor, compiler and transport versions, confidence intervals and failures. Avoid cross-host one-way latency claims without clock synchronization uncertainty.

## Gates
1. Codec golden vectors and differential Rust/Python tests.
2. Fuzzing and memory/resource bounds.
3. Authenticated transport and authorization failure tests.
4. Backpressure under slow-reader fault injection.
5. Fair external baselines and replication.
6. Only then consider assembly optimizations and protocol standardization.

No benchmark results or security certifications are asserted here.
