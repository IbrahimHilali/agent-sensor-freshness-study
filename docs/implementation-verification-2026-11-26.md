# Implementation checkpoint — 2026-11-26

Implementation repository: https://github.com/IbrahimHilali/physical-protocols

## Delivered in source
- Canonical MPCC v0.1 wire vectors in `conformance/mpcc-v0.1-vectors.json`.
- Python tests for valid/invalid vectors and corresponding Rust golden-vector cases.
- Experimental default-deny Python capability policy for simulated MRP actions.
- Four policy unit tests.
- Transport and authorization threat model with explicit negative tests.

## Evidence boundary
The vectors were independently checked against Python `struct.pack('!4sBBIQI', ...)` for the three valid fixtures. This is **not** an end-to-end Rust/Python runtime interoperability test. Rust compiler and Cargo were unavailable in the local execution environment; Rust test execution and GitHub CI outcome are not verified. The newly pushed Python tests were not executed against a checkout of the repository in this step.

No QUIC/TLS session, certificate verification, identity binding, command deduplication, or real hardware actuation exists in this milestone.

## Next gate
Execute the complete Python and Rust suites in CI, verify differential decoding and malformed vectors, then implement a mature QUIC/TLS 1.3 transport with authenticated peer identities and capability binding. Fail closed on missing/invalid identity. Do not describe the isolated authorization policy as secure remote access.
