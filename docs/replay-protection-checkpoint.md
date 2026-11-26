# R5 implementation checkpoint: replay protection

The implementation repository now includes a SQLite-backed bounded replay ledger, certificate-fingerprint-bound simulated command admission, strict action capability validation and deadline rejection. See [implementation details](https://github.com/IbrahimHilali/physical-protocols/blob/main/docs/security/replay-protected-simulation.md).

**Status: experimental, tests committed but not verified passing.** The optional replay-protected server path is TLS/TCP, not QUIC. No exactly-once actuation, distributed replay consensus, cancellation, certificate revocation, independent safety controller or hardware-in-loop validation is claimed. The design intentionally rejects retries after a persisted claim, even if a simulated acknowledgement was lost.
