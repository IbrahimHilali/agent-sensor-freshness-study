# Specification alignment and implementation contract

**Status:** experimental, non-normative. **Date:** 2026-11-26.

The current running reference is **MPCC v0.1**, not the earlier `MSP1` sketch. See [wire spec](https://github.com/IbrahimHilali/physical-protocols/blob/main/docs/spec/mpcc-wire-v0.1.md).

## MPCC v0.1 frame
| Byte offset | Bytes | Field |
|---|---:|---|
| 0 | 4 | ASCII `MPCC` |
| 4 | 1 | version = 1 |
| 5 | 1 | kind: observation=1, action request=2, action result=3, error=4 |
| 6 | 4 | stream ID, unsigned big-endian |
| 10 | 8 | sequence, unsigned big-endian |
| 18 | 4 | payload length, unsigned big-endian |
| 22 | N | opaque payload, maximum 1 MiB |

Reject unsupported kinds, versions, invalid lengths, truncated frames and trailing bytes. Example payloads are JSON, not a production serialization decision.

## Proposed next version requirements (NOT implemented)
- Transport abstraction with QUIC/TLS 1.3 for authenticated remote sessions and Unix sockets for local communication.
- Explicit peer identity, capability-scoped authorization, protocol/schema negotiation and replay policy.
- Bounded frame size, bounded pending and transport buffers, per-subscriber flow control, stream cancellation and error handling.
- MSP schema descriptors, timestamp clock domains, units, provenance, quality and delivery guarantees.
- MRP command lifecycle, deduplication/idempotency, deadlines, cancellation, safety supervision.
- SIMD/assembly only as optional measured optimization with portable Rust fallback.

**Compatibility rule:** do not silently change MPCC v0.1 header to the former `MSP1` format. Introduce a versioned extension or a separately negotiated wire version with golden vectors and migration tests.

**Security warning:** current loopback TCP example has no encryption/authentication and MUST NOT be exposed to untrusted networks or real hardware.
