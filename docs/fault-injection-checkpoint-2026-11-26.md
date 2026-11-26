# Fuzzing and fault-injection checkpoint — 2026-11-26

Implementation: [physical-protocols `docs/security/fault-injection.md`](https://github.com/IbrahimHilali/physical-protocols/blob/main/docs/security/fault-injection.md). Roadmap rows R2 and R6.

## Evidence (local, Python 3.13, Rust 1.97 stable + nightly for cargo-fuzz)
- Seven cargo-fuzz targets: MPCC frame codec, MRP envelope parser, MSP observation parser, MSP stream state machine against a reference model, durable MRP ledger against an independent spec model (restarts, clock rollback, capacity, peer isolation), arbitrary ledger database files, and power loss at any I/O point. About 60 million executions with no remaining finding.
- Four atheris harnesses for the Python reference (about 100 million executions) and Hypothesis properties in the stable suite.
- The coverage-guided corpora are replayed through both Python and Rust on every test run and must agree.
- Power-loss model: a recording SQLite VFS rebuilds the disk image after a cut at any write, sync, truncate or delete, losing, reordering or tearing (512-byte sectors) unsynced writes. For every cut, the recovered ledger must equal the state after the last acknowledged operation or the one in flight, then follow the documented recovery rules.
- Process crashes: a child process is killed before every SQL statement of three workloads; the surviving file is reopened alternately by Python and Rust with identical results.

## Findings fixed
1. A power cut just after a commit could roll back an acknowledged transaction in every SQLite store, because `synchronous=FULL` in rollback-journal mode does not fsync the directory after the commit's journal delete. Reproduced effects: clock high-water mark moved backwards, a consumed command ID was accepted again, a recovery transition was lost. Fixed with a verified `PRAGMA synchronous=EXTRA` in both languages.
2. A damaged ledger file could crash the Python ledger with `UnicodeDecodeError` instead of failing closed (found by atheris).
3. The Python MSP store accepted non-ASCII digit sequences, values beyond `u64`, negative or non-integer counters, and leaked raw SQLite errors; the Python ledger accepted non-text identity fields. Rust rejected all of these. Both now fail closed identically (found by differential tests on damaged values).

## Research implication
Durability of replay protection is a storage-configuration property, not only a schema property. Any MRP implementation must specify fsync behaviour for its commit path; "acknowledged" must mean "survives power loss". This belongs in the MRP specification's conformance requirements.

## Limits
The model trusts that storage honours fsync and does not corrupt synced data. No fuzzing through live TLS/QUIC sessions, no concurrent multi-process writers under power loss, no real hardware power cuts, no independent review. No security certification or production readiness is claimed.
