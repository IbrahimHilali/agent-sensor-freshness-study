# External security review — scoping package

**Purpose:** everything an independent reviewer (security firm, university group or individual researcher) needs to quote and start a review of the MSP/MRP implementation without a kickoff meeting. Prepared 2026-11-27.

**Read first:** [internal security review 2026-11-27](internal-security-review-2026-11-27.md) (known findings, do not re-report) and the [threat model](https://github.com/IbrahimHilali/physical-protocols/blob/main/docs/security/transport-threat-model.md).

## 1. System in one paragraph
MPCC is a small binary framing layer (22-byte header, payload ≤ 64 KiB). On top of it, **MSP** carries sensor observations and **MRP** carries robot commands (`inspect`, `stop`) with a durable lifecycle (submit, status, cancel, deadlines, restart recovery). There are two implementations that must accept exactly the same inputs: a **Python reference** (TLS 1.3 over TCP, Unix sockets) and a **Rust** implementation (QUIC via quinn/rustls, Unix sockets). Identity is the SHA-256 of the verified client certificate (or `unix-uid:N` from `SO_PEERCRED`); grants are exact `(principal, action, target)` tuples; all durable state is SQLite with a shared schema. Everything is simulation only; nothing drives hardware.

## 2. Review goals (in priority order)
1. Can anyone act without a valid identity, or act outside their grants? (auth, capability checks, identity binding across rotation)
2. Can a used command ID ever be accepted again, or a command state move backwards? (replay ledger, clock marks, crash and power-loss behaviour)
3. Can revocation or rotation be bypassed, delayed or undone? (credential store, CRLs, reload)
4. Do Python and Rust ever disagree on whether an input is valid? (parser differentials are a security bug here)
5. Can one authenticated or unauthenticated peer deny service to others? (connection, stream, frame, ledger and bridge bounds)
6. Is the ROS 2 bridge a confused deputy beyond what is documented?

## 3. In scope
Repository [physical-protocols](https://github.com/IbrahimHilali/physical-protocols), at the commit named when the engagement starts (latest `main` after the internal-review fixes merge). About 5,800 lines of product code.

| Component | Paths | Focus |
|---|---|---|
| Wire codec | `rust/src/lib.rs`, `src/physical_protocols/core.py` | header validation, size limits, Python↔Rust equivalence |
| Strict JSON profiles | `rust/quic/src/strict_json.rs`, `rust/quic/src/msp.rs`, `rust/quic/src/lifecycle.rs` (`parse_envelope`), `src/physical_protocols/profiles.py`, `lifecycle_server.py` | duplicate keys, numbers, UTF-8, exact fields, depth |
| QUIC transport | `rust/quic/src/lib.rs`, `network.rs`, `rotation.rs` | mTLS config, ALPN, 0-RTT off, stream/frame handling, non-loopback scope, Retry, migration |
| TLS/TCP transport | `src/physical_protocols/tls_transport.py`, `tls_rotation.py`, `secure_server.py`, `lifecycle_server.py`, `lifecycle_client.py` | context settings, CRL handling, hot reload |
| Unix sockets | `rust/quic/src/uds.rs`, `src/physical_protocols/unix_transport.py` | peer credentials, socket file creation and removal, directory checks |
| Authorization and credentials | `rust/quic/src/lib.rs` (`Capabilities`), `credentials.rs`, `src/physical_protocols/authorization.py`, `credential_store.py` | principal mapping, revocation, rotation, clock handling, CLI |
| Durable state | `rust/quic/src/lifecycle.rs`, `replay.rs`, `msp.rs`, `storage.rs`; Python `lifecycle_store.py`, `replay_store.py`, `observation_store.py`, `storage.py` | transactions, tombstones, clock marks, corruption handling, `synchronous=EXTRA` |
| MSP receiver | `rust/quic/src/msp.rs`, `src/physical_protocols/secure_observations.py`, `sensor_stream.py` | sequence/timestamp rules, persistence before "latest" |
| ROS 2 bridge | `src/physical_protocols/ros2_bridge.py`, `docs/ros2-bridge.md` | trust boundary to an unauthenticated graph |
| Test and fuzz harnesses | `rust/fuzz`, `fuzz/python`, `tests/` | whether the tests actually prove the claims in the docs |

**Optional add-on (separate quote):** the software safety supervisor (`src/physical_protocols/safety.py`, `hardware.py`, `supervised_server.py`, in review as of 2026-11-27). It needs a functional-safety reviewer, not only a security reviewer.

## 4. Out of scope
- Vulnerabilities inside rustls, quinn, OpenSSL, SQLite or the Python standard library (report misuse of them, though).
- The research repository (papers, plans), benchmarks and their numbers.
- Physical robots, real ROS 2 deployments and SROS2 configuration (no deployment exists).
- Social engineering, the GitHub organisation and hosted CI (CI is currently blocked by account billing).

## 5. Known issues (do not re-report)
SR-01 to SR-09 and O-1 to O-7 in the [internal review](internal-security-review-2026-11-27.md). Also documented limits: no OCSP, no CRL distribution, tombstones never expire, no global connection limits, the ROS 2 graph is unauthenticated without SROS2, and shared memory transport is not implemented.

## 6. Questions we most want answered
1. Is binding identity to the leaf certificate SHA-256 plus a principal map sound, or should identity come from a certificate field (SPIFFE ID, SAN) with pinning?
2. Is `max(caller clock, last write)` an adequate rollback defence, and what is the right defence against forward jumps (O-1)?
3. Is `synchronous=EXTRA` in rollback-journal mode enough for the durability claims, versus WAL with `synchronous=FULL`, on ext4 and on SD cards typical for robots?
4. Are there inputs that one implementation accepts and the other rejects? The differential fuzzers say no; we would like a second opinion on what they cannot reach.
5. Is the Python `ReloadableServerContext` (an `SSLContext` subclass that delegates `wrap_bio`) safe across Python versions?
6. Is the QUIC configuration (one bidirectional stream, no datagrams, Retry only for non-loopback peers, migration off) free of amplification or state-exhaustion issues?
7. What is the smallest change that makes the ledger's capacity safe by default (SR-02)?

## 7. Environment and how to run
- Linux x86-64 (the Unix socket peer-credential tests need Linux; some tests switch to UID 65534 and need root). Python ≥ 3.10 (tested on 3.13), Rust stable (tested on 1.97), OpenSSL CLI.
- `python3 -m pip install -e '.[test]'` then `bash scripts/verify-ci.sh` runs every gate (about 10 minutes).
- `bash scripts/release-check.sh` adds release builds, lockfile drift, repeated network tests, power-loss injection and a benchmark smoke run.
- `bash scripts/fuzz.sh SECONDS` runs coverage-guided fuzzing (needs nightly Rust, `cargo install cargo-fuzz`, `pip install -e '.[fuzz]'`). Seven cargo-fuzz targets: `envelope`, `frame`, `ledger_file`, `ledger_ops`, `observation`, `power_loss`, `sensor_stream`.
- All test PKI is generated on the fly with OpenSSL; no secrets are needed.

## 8. Suggested shape and effort
| Phase | Content | Indicative effort |
|---|---|---|
| A. Design review | threat model, identity and principal model, clock and durability design, bridge trust boundary | 2–3 days |
| B. Code review | the in-scope table above, both languages | 5–7 days |
| C. Testing | targeted fuzzing of differentials, crash/power-loss on the credential store, slow-peer and exhaustion tests, CRL and reload edge cases | 3–4 days |
| D. Report and retest | findings with severity, fix verification | 1–2 days |

Total about 2–3 reviewer-weeks. A smaller phase A + B-only engagement (about 1.5 weeks) still covers goals 1–4.

## 9. Deliverables expected
- Findings with severity (CVSS 4.0 or the reviewer's scale), affected paths, reproduction steps or a failing test, and a recommended fix.
- An explicit statement of what was and was not reviewed, and at which commit.
- A retest note after fixes.
- Permission to publish the report or a summary in the research repository.

## 10. Rules of engagement
- Work on a local clone; there are no hosted services to test.
- Report findings privately to the repository owner (GitHub: `IbrahimHilali`) before any public issue.
- No license has been chosen for the code yet; the engagement contract must cover use of the code for review.
