# ADR-0002: MSP v0.3 — AI-native semantics with pluggable transports
Date: 2026-11-26
Status: **Accepted for research; pending implementation validation**

## Context
MSP should not be defined merely as a faster MCP replacement. Sensor interoperability requires time domains, provenance, bounded streaming, schema compatibility, and explicit access control. ROS 2/DDS, Zenoh, and MQTT already solve substantial parts of transport and pub/sub.

## Decision
1. Keep MSP independent of MCP and ROS 2. Neither is required on the core observation path.
2. Define stable sensor observation semantics independently of a transport. Support adapters for local shared memory, QUIC and serial/field buses subject to feasibility.
3. Target Rust for the production runtime; retain Python as a conformance reference. Do not claim Rust/assembly speed advantages without profiling.
4. Provide three observation modes: raw, event, hybrid. The hybrid profile must preserve bounded raw access and report dropped samples.
5. Make MRP a separately versioned robotics *semantic profile* with a ROS 2 bridge first, not a new robot transport by default.
6. Separate observation authorization from actuation. No unvalidated AI output may bypass deterministic safety controls.
7. Evaluate against MCP, ROS 2/DDS, Zenoh, MQTT using equivalent payloads, security, QoS and topology.

## Consequences
The previously proposed fixed 40-byte frame remains a prototype codec only. A new versioned envelope, schema negotiation, time domains, and extension behavior require design before interoperability claims. A dedicated wire protocol must justify itself against an MSP semantic profile on existing transports.

## Alternatives
- Entirely custom network stack: rejected for initial development because of security, maintenance and validation burden.
- ROS 2/DDS only: viable for robotics but not mandated for heterogeneous IoT/edge devices.
- MCP on data path: optional integration bridge, not required for high-frequency sensor traffic.

## Validation gates
- Conformance fixtures and cross-language roundtrips.
- Measured bounded queue behavior, drop counters and clock uncertainty.
- Authenticated QUIC transport with capability-scoped streams.
- Benchmark suite and reproducible data.
- ROS 2 bridge interoperability and safety review.

## Repository separation
Research documents and independent benchmark methodology live here. Implementation changes must go to the verified physical implementation repository, whose URL is not yet established in this research context. Do not infer its identity from similarly named repositories.
