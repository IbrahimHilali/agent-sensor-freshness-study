# MSP v0.1 — exploratory protocol sketch (NOT a standard)

## Principles
Transport-agnostic, binary-capable, bounded memory, typed observations, explicit time domains, secure-by-default remote sessions, separation of sensor observation from actuation.

## Proposed frame (illustrative; not frozen)
| Field | Size | Meaning |
|---|---:|---|
| magic | 4 bytes | `MSP1` |
| version | 1 byte | draft protocol version |
| flags | 1 byte | data/control, compression, priority |
| header_length | 2 bytes | bounded header size |
| payload_length | 4 bytes | bounded payload length |
| stream_id | 8 bytes | negotiated stream identity |
| sequence | 8 bytes | per-stream monotonic counter |
| capture_time_ns | 8 bytes | monotonic clock domain negotiated per peer |
| schema_id | 4 bytes | negotiated type descriptor |
| extensions | variable | TLV: clock domain, uncertainty, provenance, quality, units |
| payload | variable | schema-defined bytes |

All multibyte integers network byte order. Reject unknown critical extensions; ignore unknown noncritical extensions. Set negotiated maximum frame size; no unbounded allocations. Authentication and integrity depend on the transport and session profile; this frame alone does not provide security. Fragmentation, schema canonicalization, replay windows, and control messages are OPEN DESIGN ISSUES.

## Control messages (candidate)
HELLO, CAPABILITIES, DESCRIBE_STREAM, SUBSCRIBE, SUBSCRIBE_ACK, CREDIT, UNSUBSCRIBE, HEARTBEAT, ERROR, CLOSE. Require explicit protocol version and security negotiation.

## MRP profile (separate namespace)
Robot-state observations, joint-state schema, pose/transform frame references, intent request, capability advertisement, and safety envelope. Commands require a separately authorized channel and deterministic local controller; never permit raw LLM output to directly bypass safety interlocks.

## Non-goals v0.1
No custom radio PHY; no new hard real-time scheduler; no universal replacement for DDS/ROS 2; no autonomous safety-critical actuation; no requirement to route data via MCP.