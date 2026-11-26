# Differential conformance checkpoint — 2026-11-26

Implementation: https://github.com/IbrahimHilali/physical-protocols

## Added
- Rust CLI `rust/src/bin/mpcc-roundtrip.rs` decodes and re-encodes a supplied hexadecimal MPCC frame, returning nonzero on rejection.
- Python `tests/test_rust_differential.py` launches the compiled Rust binary and compares canonical bytes with Python for shared valid/invalid fixtures and deterministic generated payloads.
- Dedicated GitHub Actions `interoperability` job installs Rust and Python and runs differential tests.
- Python `tests/test_parser_robustness.py` adds deterministic roundtrip, header mutation, truncation and trailing-byte tests.

## Verification boundary
These files are committed, but GitHub Actions execution and passing status have not been observed in this session. The local environment lacks Cargo. The deterministic robustness tests are not coverage-guided fuzzing. No QUIC implementation has been delivered; Python mTLS/TCP remains a loopback-only experimental reference.

## Research milestone updates
R2 has a runnable cross-language differential test harness pending execution. R6 has additional deterministic negative parser tests pending execution. R3 remains partial (TLS/TCP reference), with Rust QUIC and identity-bound command lifecycle not implemented.

## Required next evidence
Obtain successful CI run and archive logs, then add coverage-guided Rust fuzzing, negative authenticated QUIC handshake tests and bounded-flow stress cases.
