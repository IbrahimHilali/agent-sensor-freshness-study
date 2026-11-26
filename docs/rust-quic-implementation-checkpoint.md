# R3 QUIC implementation checkpoint

The implementation repository now includes a Rust `mpcc-quic` crate using Quinn/rustls with mutual certificate verification, ALPN, SHA-256 certificate-bound capabilities, bounded MPCC frames, loopback-only experimental listener, disabled 0-RTT, and simulated-only action handler. See [implementation specification](https://github.com/IbrahimHilali/physical-protocols/blob/main/docs/security/rust-quic-experimental.md).

**Status: source committed; compilation and handshake not verified.** CI build/test/clippy job configured but outcome not observed. The Python TLS/TCP replay ledger is not integrated into QUIC. Before R3 acceptance, require passing compile and real QUIC mutual-auth tests, wrong CA/hostname and unauthorized capability negatives, stream/resource stress tests, key lifecycle, durable replay-safe command envelopes, and safety isolation. No physical control readiness claimed.
