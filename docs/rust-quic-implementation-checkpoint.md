# R3 QUIC implementation checkpoint

The implementation repository now includes a Rust `mpcc-quic` crate using Quinn/rustls with mutual certificate verification, ALPN, SHA-256 certificate-bound capabilities, bounded MPCC frames, loopback-only experimental listener, disabled 0-RTT, and simulated-only action handler. See [implementation specification](https://github.com/IbrahimHilali/physical-protocols/blob/main/docs/security/rust-quic-experimental.md).

**Status: source committed; compilation and handshake not verified.** CI build/test/clippy job configured but outcome not observed. The Python TLS/TCP replay ledger is not integrated into QUIC. Before R3 acceptance, require passing compile and real QUIC mutual-auth tests, wrong CA/hostname and unauthorized capability negatives, stream/resource stress tests, key lifecycle, durable replay-safe command envelopes, and safety isolation. No physical control readiness claimed.

## Subsequent acceptance-test implementation

Added Rust integration tests with disposable OpenSSL certificates for valid authenticated MPCC action, authorized-CA but denied capability, wrong DNS hostname, untrusted server CA and untrusted client CA. GitHub Actions invokes the test suite with uncaptured output. No Rust compiler is available locally and outbound Rust toolchain downloads fail, so compilation and CI success remain unverified. Do not advance R3 to accepted until passing logs are observed.

## Static review refinement

A test-function shadowing error was identified and fixed before CI verification. Additional negative tests cover caller-supplied identity and exact action/target escalation. The tests remain uncompiled/unexecuted locally because Cargo is unavailable; R3 acceptance remains blocked on observed passing CI logs. Rust QUIC replay durability remains unimplemented.

## R5 durable replay integration checkpoint

Rust QUIC now has an optional replay-protected simulated action handler, backed by a transactional bounded SQLite ledger keyed by authenticated certificate fingerprint and command ID. Source tests cover duplicate claims, capacity, expiry, concurrency, QUIC reconnects and reopening the server and database. The legacy simulated handler is not replay protected. **The Rust source and tests have not been compiled or run in this session.** R5 acceptance requires observed passing CI, crash/restart fault injection, clock rollback handling, and a reviewed command state machine; no hardware use is permitted.

## Clock rollback defense checkpoint

Added a SQLite transactional last-observed-time high-water mark to the Rust QUIC replay ledger. Backward clock jumps deny claims across server restarts; unit tests added. Limitations: local wall clock and SQLite file remain host-controlled, expired IDs can be reused after cleanup, and all Rust tests still require observed compilation/CI results. R5 remains open.

## Tombstone retention refinement

Security review identified expired command-ID reuse following SQLite expiry cleanup. Rust QUIC now retains all accepted command IDs as tombstones, including across restarts, with fail-closed capacity exhaustion. Unit tests cover expiry/restart reuse denial and independent SQLite connections. Operational concern: ledger eventually fills; a safe epoch/retention scheme needs formal design. Cargo and remote CI results are not verified, so the acceptance gate is still open.

## Parallel engineering tracks

In addition to Rust QUIC acceptance work, Python MSP observation stream validation (monotonic sequence, gaps, timestamp regression, payload bound) and Python MRP simulated command lifecycle (pending/accepted/running/terminal transitions, deadlines, cancellation) were committed with tests. Eight sensor-stream tests passed in a locally reconstructed dependency harness; MRP and full repository CI have not been executed. Integration and hardware safety remain future milestones.

## Authenticated transport integration checkpoint

The Python loopback mTLS/TCP simulation server now optionally records MRP ACCEPTED lifecycle state after certificate-bound durable replay admission. A new end-to-end test covers acceptance and duplicate denial. The state mapping is in-memory only and is not a Rust QUIC integration. Eight MSP sensor-stream tests passed locally against reconstructed dependencies. Full Python repository CI and Rust Cargo/Clippy CI remain unverified because this environment cannot obtain the full GitHub checkout or Rust toolchain.

## Local verification and lifecycle completion checkpoint (2026-11-26)

Hosted GitHub Actions never executed: every job is refused by an account billing/spending-limit block. The full implementation repository was therefore verified locally with `scripts/release-check.sh` (Python 3.13, Rust 1.97, OpenSSL 3): 113 Python tests, 60 Rust tests, Clippy on both crates, release builds, lockfile drift and three repeated network runs all passed.

Implemented in [physical-protocols PR #1](https://github.com/IbrahimHilali/physical-protocols/pull/1):
- Durable MRP lifecycle (submit, status, cancel) over Python mTLS and Rust QUIC, sharing one SQLite format. Restart recovery keeps accepted commands, fails running ones (outcome unknown) and expires overdue ones.
- MSP observations over QUIC with durable per-certificate sequence and timestamp high-water marks shared with Python.
- Live certificate revocation for commands and observations.
- Cross-language conformance fixtures, a shared-ledger differential suite and seeded mutation fuzzing (about 600 000 extra inputs agreed).

Bugs found by running the code: a QUIC restart test broken by the five-minute deadline bound, Clippy failures, expired-ID reuse in the Python ledger, a lost final reply at the QUIC request bound, and several parser divergences between Python and Rust.

Still open: independent security review, hardware safety supervision, OCSP (key rotation and CRLs: see [checkpoint](key-rotation-revocation-checkpoint.md)), backup and power-loss fault injection, coverage-guided fuzzing, benchmarks, Unix sockets and ROS 2. No hardware use is permitted.
