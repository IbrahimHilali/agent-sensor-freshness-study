# MSP v0.3 evaluation matrix

| Dimension | Levels |
|---|---|
| Semantic layer | MSP schema profile / native baseline |
| Transport | shared memory (local), QUIC (remote), ROS 2/DDS, Zenoh, MQTT |
| Encoding | binary MSP draft, JSON/base64, baseline native |
| QoS | latest-only, bounded-reliable, bulk, event-priority |
| Perception | raw, event, hybrid |
| Workload | IMU, environment, audio, camera, multi-sensor burst |
| Topology | loopback, wired LAN, constrained wireless, edge host |
| Security | matched encryption/authentication; isolated policy-overhead run |

Measure capture-to-ingress latency with clock uncertainty; p50/p95/p99/p99.9, CPU, memory, bandwidth, jitter, drop/stale rates, reconnect, power where supported, task accuracy and missed-event rate.

Fairness: do not treat MCP tool calls and raw DDS telemetry as identical semantic operations. Distinguish application integration comparisons from raw transport benchmarks. Preserve equivalent batching, authentication, queue limits and subscriber work.

**Stop/pivot condition:** if MSP semantics work equally well as a profile over existing middleware, avoid creating a new transport standard.
