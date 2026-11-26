# Research and implementation roadmap

- **M0: literature + design debate** — baseline matrix, research questions, explicit novelty test. Status: draft.
- **M1: protocol specification** — versioning, wire grammar, schema registry, error handling, security, QoS. Status: initial sketch only.
- **M2: prototype** — Rust/C++ codec, simulated device adapter, local subscriber, fuzz and property tests. Status: not started.
- **M3: benchmark suite** — reproducible MCP/ROS 2/DDS/Zenoh/MQTT comparison. Status: not started.
- **M4: MRP profile** — ROS 2 bridge, coordinate frames, capability permissions, safety review. Status: not started.
- **M5: peer review** — independent replication, academic manuscript revision, governance/licensing. Status: not started.

Decision checkpoint after M3: continue independent wire protocol, pivot to interoperability profile, or discontinue based on evidence.