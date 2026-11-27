# Transport completeness checkpoint — 2026-11-26

Implementation: [physical-protocols](https://github.com/IbrahimHilali/physical-protocols), branch `claude/project-thread-tb0q2t`. Spec: `docs/spec/mpcc-unix-socket-v0.1.md` there.

## What changed (R3)
- **Unix domain socket transport**, Python and Rust. Identity is the kernel-reported peer UID (`SO_PEERCRED`), checked against an explicit allowlist and mapped to `unix-uid:<uid>`, a namespace disjoint from certificate fingerprints. Socket file `0600` in an owner-only directory; stale sockets replaced, other files never removed.
- The UDS path serves the **full MRP lifecycle** (submit/status/cancel, durable ledger, restart recovery, replay rejection, revocation, 32-request bound) and **MSP streams** (durable sequence/timestamp high-water marks, revocation, 1024-frame bound), with the same envelopes and fail-closed behaviour as mTLS and QUIC.
- **Python↔Rust interop over UDS**: a Python client drives the Rust server, then a Rust client drives the Python server on the same socket path and SQLite ledger.
- **Opt-in non-loopback QUIC**: `NetworkScope` CIDR allowlist, concrete-address binds only, QUIC Retry address validation for non-loopback peers, connection migration disabled. Tested over the host's real non-loopback address.

## Evidence
`bash scripts/release-check.sh` in a full checkout (Python 3.13, Rust 1.97, OpenSSL), including three repeats of the network and Unix socket tests. Foreign-UID refusal is tested as root by switching to UID 65534, both by file mode and, with the file mode opened, by peer credentials. Hosted CI remains blocked by account billing.

## Hypotheses still open
- UID-level identity is adequate only when the robot bridge runs under a dedicated UID; per-process binding is not implemented.
- Non-loopback QUIC was exercised on one host only; no multi-host, NAT, IPv6-interface or load testing.
- Shared memory transport, key rotation and hardware safety remain out of scope here.
