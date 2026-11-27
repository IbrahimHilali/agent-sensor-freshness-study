# Internal security review — 2026-11-27

**Status:** internal pass by the implementation team (AI-assisted), **not an independent review**. It narrows the scope for an external reviewer; it does not replace one. See the [scoping package](external-review-scoping-package.md).

**Code reviewed:** [physical-protocols](https://github.com/IbrahimHilali/physical-protocols) `main` at `879c482` (PRs #1–#4) plus PR #5 (fuzzing and fault injection), merged together as they will ship. The fixes below are on branch `claude/project-thread-sszxp7`. The in-flight software safety supervisor (branch `claude/project-thread-iykxvf`) was only skimmed (observation O-6).

**Method:** manual review of every Python and Rust module on the trust path, guided by the [threat model](https://github.com/IbrahimHilali/physical-protocols/blob/main/docs/security/transport-threat-model.md). Each fix has a regression test that fails on the old code. Verification: `bash scripts/verify-ci.sh` passed locally on the combined tree (hosted CI is blocked by account billing).

## Summary
| ID | Severity | Area | Finding | Status |
|---|---|---|---|---|
| SR-01 | High | Key revocation, durability | Credential stores (Python and Rust) did not set `synchronous=EXTRA`; a power cut could roll back an acknowledged revocation or rotation | Fixed |
| SR-02 | Medium | Command lifecycle, availability | One authenticated principal can fill the shared ledger with permanent tombstones and lock every other principal out | Mitigation added (opt-in per-principal quota); default unchanged |
| SR-03 | Medium | ROS 2 bridge | Any ROS node could query or cancel any command of the bridge certificate, including ones submitted elsewhere, and could cancel a `stop` another node issued; the allowlist did not apply to `cancel` | Fixed |
| SR-04 | Medium | Key revocation | After a rotation, revoking a principal's original fingerprint leaves its current key working; there was no way to revoke an identity | Fixed (`revoke_principal`) |
| SR-05 | Low | TLS, CRLs | Python loaded the CRL file with `load_verify_locations`, so a certificate in that file became a trust anchor | Fixed |
| SR-06 | Low | QUIC and Unix socket input | Per-read timeouts let a peer trickle one byte every few seconds and hold a connection for hours | Fixed (whole-frame deadline) |
| SR-07 | Low | ROS 2 bridge robustness | A non-JSON reply from the server raised an uncaught error that stopped the bridge's forwarding task | Fixed (no dedicated test) |
| SR-08 | Low | Integration | After PRs #2 and #3 met, two Unix socket tests discarded the now-fallible `revoke` result and `clippy -D warnings` failed | Fixed (also fixed independently on `main`) |
| SR-09 | Low | Integration | PR #5's `ledger_ops` fuzz oracle still encoded the old clock rule that PR #4 changed, and its lockfile lacked PR #2's `libc`; the combined tree failed `verify-ci.sh` | Fixed (model updated after checking PR #4's argument) |

No finding allowed an unauthenticated peer to act, a peer to act outside its grants, or a used command ID to be accepted again in normal operation.

## Findings

### SR-01 (High): credential store could lose acknowledged revocations on power loss
**Where:** `src/physical_protocols/credential_store.py`, `rust/quic/src/credentials.rs`.
**What:** PR #5 found that SQLite's default `synchronous=FULL` in rollback-journal mode can roll back a committed transaction after a power cut, and made every store call `harden()`. PR #3 added the credential store in parallel, so it never got the setting.
**Impact:** an operator revokes a compromised key, gets success, the host loses power, and on restart the key is accepted again. The same applies to rotation retirements and the credential clock mark.
**Fix:** both stores call `harden()` and fail closed if SQLite refuses. **Tests:** `test_store_is_opened_with_synchronous_extra` (Python), `store_is_opened_with_synchronous_extra` (Rust).
**Follow-up:** add the credential store to the power-loss simulator in `rust/fuzz`, and add a check that every `sqlite3.connect`/`Connection::open` in the tree goes through `harden()`.

### SR-02 (Medium): shared ledger capacity is a permanent lock-out lever
**Where:** `CommandLedger` in both languages.
**What:** accepted command IDs are kept forever as tombstones (by design, for replay safety) and the capacity check is global. A principal with any `inspect` grant can submit `capacity` commands (10,000 in the Rust binary) over a few hundred connections, after which every principal is refused forever, including `stop`.
**Fix:** optional per-principal quota: Python `CommandLedger(..., peer_capacity=N)`, Rust `CommandLedger::open(..)?.with_peer_capacity(N)?`. Default stays equal to capacity to keep the shared ledger format and existing deployments unchanged. **Tests:** `test_one_principal_cannot_exhaust_the_shared_ledger` (Python), `one_principal_cannot_exhaust_the_shared_ledger` (Rust).
**Still open:** the default; retention/epochs so tombstones can be retired safely; rate limiting per principal. The supervised server (in flight) sends `stop` to the safety supervisor before the ledger, which keeps physical stop working even when the ledger refuses.

### SR-03 (Medium): ROS 2 bridge confused deputy on status and cancel
**Where:** `src/physical_protocols/ros2_bridge.py` (`RosToMrp.on_command`).
**What:** the bridge allowlist applied only to `submit`. Every `status` and `cancel` was forwarded with the bridge certificate. On an unauthenticated graph any node could enumerate and cancel commands of the bridge principal, including commands submitted through other channels with the same certificate, and could cancel a `stop` another node had submitted.
**Fix:** status and cancel are forwarded only for IDs this bridge submitted and still holds (`reason: unknown` otherwise); a repeated submit of a held ID is refused locally (`duplicate`); cancel is forwarded only for actions in `cancellable`, which defaults to every allowed action except `stop`. **Tests:** `test_status_and_cancel_only_for_commands_this_bridge_submitted`, `test_stop_is_not_cancellable_from_ros_by_default`, `test_duplicate_submit_is_rejected_locally`.
**Still open:** nodes on the same graph still share one identity. SROS2 access control on the command topic is required for any shared deployment.

### SR-04 (Medium): no way to revoke an identity after rotation
**Where:** credential store, both languages.
**What:** grants name a principal (the first fingerprint). After `rotate(a, b)`, `revoke(a)` revokes only certificate `a` (already retired) and `b` keeps every grant. The operator procedure for a lost device was easy to get wrong.
**Fix:** `revoke_principal(principal)` revokes the principal's fingerprint and every key rotated under it in one transaction, and refuses a rotated key passed as a principal. CLI `revoke-principal` in Python and `mpcc-credentials`. **Tests:** Python and Rust unit tests plus `test_principal_revocation_is_identical` (one file written by each language, enforced by the other).

### SR-05 (Low): CRL file could add trust anchors (Python)
**Where:** `tls_transport.server_context`.
**What:** OpenSSL's `load_verify_locations(cafile=crl)` loads every PEM block, so a CA certificate appended to the CRL file (by mistake or by whoever can write that file) became trusted for client authentication. The Rust verifier reads only CRLs from that file.
**Fix:** the file must contain only `X509 CRL` blocks. **Test:** `test_crl_file_cannot_add_trust_anchors` (also covers `reload`, which keeps the previous credentials).

### SR-06 (Low): slow-read connection holding
**Where:** `read_stream_frame` (QUIC), `uds::read_frame` (Rust Unix socket).
**What:** each read had its own 5 s timeout. A peer sending one byte every 4 s held a QUIC observation connection for up to 1,024 frames × about 2 minutes. Python already used one deadline per frame.
**Fix:** one 5 s deadline for the whole frame. **Tests:** `trickled_request_is_cut_off_after_one_io_timeout` (QUIC, fails on the old code), `trickled_frame_is_cut_off_after_one_io_timeout` (Unix socket).

### SR-07 (Low): bridge forwarder crash on malformed reply
`MtlsLifecycleClient.request` now maps undecodable replies to `LifecycleRequestRejected`. The server is authenticated, so this is robustness rather than an attack path.

### SR-08 (Low): integration regression
`rust/quic/tests/uds_lifecycle.rs` ignored `revoke()`'s `Result` after PR #3 made it fallible. A test that ignores a failed revocation could pass while revocation is broken; now `.unwrap()`.

### SR-09 (Low): fuzz oracle out of date with the clock rule
**What:** PR #4 stopped persisting the ledger clock mark on read-only requests (an in-process mark still guards them). PR #5's independent `ledger_ops` model expected every accepted request to raise the persisted mark, so its corpus failed with "clock rollback accepted at open" once both were merged. Separately, `rust/fuzz/Cargo.lock` lacked the `libc` dependency PR #2 added to `mpcc-quic`, so `--locked` failed.
**Assessment of PR #4's rule:** sound. A read that changes nothing reports state that was written together with a mark at least as new as the time it used. The only thing a read can learn from the passage of time alone is an expiry, and discovering an expiry is a write that persists the mark. After a restart at a time between the last write and the last read, every answer already given is still true. The in-process mark still rejects rollback below the newest read within one process.
**Fix:** the model now tracks the persisted mark (state changes and open) and the in-process mark (every accepted request, lost on restart) separately, matching `docs/spec/mrp-lifecycle-v0.1.md`; lockfile updated.

## Observations (not changed)
- **O-1 Trusted time.** Clock marks protect against rollback but not against a forward jump. A far-future clock makes the ledger refuse every request until real time catches up, and a rotation done under it keeps the old key valid until that time plus grace. Needs a bounded-step check or a trusted time source before deployment.
- **O-2 Admission control.** The libraries bound work per connection but not the number of connections, handshake rate or per-principal request rate. The binaries' accept loops spawn without limit.
- **O-3 `rotate(old, new)`** accepts any `new` that has no row, including a fingerprint that is already in use as an implicit principal with its own grants. That would silently merge two identities. Operator error, but cheap to refuse.
- **O-4 Unix socket directory:** only the immediate parent is checked for ownership and mode.
- **O-5 Python handlers** let `sqlite3` errors escape as unhandled task exceptions. The connection is closed (fail closed), but the log is noisy.
- **O-6 Supervised server (in flight):** a `stop` whose target is not a registered device stops every device. Any principal granted `stop` on any unregistered target can therefore stop everything. Fail-safe by design, but grants should be validated against registered targets.
- **O-7 MSP→ROS 2:** two grants that publish the same sensor name to different topics silently keep only the last topic.

## What this pass did not cover
Cryptographic library internals (rustls, quinn, OpenSSL, SQLite), side channels, the build and supply chain, multi-host or NAT deployments, real ROS 2/SROS2, hardware and the safety supervisor, and denial of service under real load. These are in the external scope.
