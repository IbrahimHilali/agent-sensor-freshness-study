# Key rotation and durable revocation checkpoint (2026-11-26)

Implemented in the [implementation repository](https://github.com/IbrahimHilali/physical-protocols) (see `docs/security/key-rotation-revocation.md` there). Loopback and simulation only; verified locally with `scripts/release-check.sh` because hosted CI is blocked by an account billing limit.

## What exists
- **Durable revocation list** in SQLite, one schema shared by Python and Rust. Revocation is permanent, survives restarts, and applies to the next request of a running server, including open connections, even when written by another process (operator CLI).
- **Zero-downtime client key rotation.** A rotated certificate joins its predecessor's *principal*; both keys work during a bounded grace period, after which the old key is retired. Grants, command ownership, replay protection and MSP stream state follow the principal. A persisted clock high-water mark stops a rolled-back clock from reviving retired keys.
- **X.509 CRLs at the handshake**, OpenSSL in Python and rustls/webpki in Rust, with identical decisions for revoked, unrevoked, unknown-status (no CRL for the issuing CA) and expired-CRL cases.
- **Hot reload of server credentials** (server certificate, client CAs, CRL) for new handshakes without dropping established sessions; a failed reload keeps the previous credentials.

## Evidence
- Python: store unit tests, mTLS tests for CRL reload, server certificate rotation, client key rotation across a restart, revocation of an open session and MSP sensor rotation.
- Rust: store unit tests and QUIC tests for the same scenarios.
- Python/Rust: shared-file tests in both directions, a 150-step randomized differential run over one store with clock rollback, and one OpenSSL-issued CRL evaluated by both TLS stacks.

## Still open
OCSP and stapling, automated CRL distribution, certificate issuance, HSM-held keys, replicated revocation state across hosts, client-side revocation of server certificates, independent security review.
