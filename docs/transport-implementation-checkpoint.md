# Transport implementation checkpoint — 2026-11-26

The implementation repository now contains:
- `src/physical_protocols/tls_transport.py`: Python TLS 1.3 server/client contexts with mutual certificate verification and certificate SHA-256 fingerprint identity.
- `src/physical_protocols/secure_server.py`: loopback-only simulated MPCC action server over TLS/TCP.
- `tests/test_tls_transport.py`: identity and authorization unit tests (not yet run in integrated checkout).
- Shared MPCC conformance vectors: three valid frames checked with Python reference encoding; Rust test execution unavailable.

## Research alignment
This is a **partial implementation of R3**, not completion: authenticated TLS/TCP is a reference stepping stone, whereas research selects **QUIC/TLS 1.3** as the primary remote transport candidate. There is no Rust QUIC server/client, validated end-to-end handshake test, certificate rotation/revocation or secure production deployment.

The example must remain loopback-only and simulated. No real robot actuation is authorized by this milestone.

## Next acceptance gate
1. Execute complete Python and Rust tests in CI; inspect CI result.
2. End-to-end mutual TLS integration: accepted client, rejected untrusted certificate, rejected wrong hostname, unauthorized fingerprint.
3. Implement Rust QUIC using maintained libraries and explicit peer identity validation, then repeat negative handshake and capability tests.
4. Bind command IDs/deadlines to verified peer identities, add durable replay prevention, bounded queues and independent safety supervisor.

Do not count code existence as verified security or interoperability.
