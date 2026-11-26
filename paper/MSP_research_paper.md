# Model Sensor Protocol (MSP): Toward a Binary, Event-Driven, AI-Native Interface for Physical Sensing

**Research manuscript — version 0.1 (2026-11-26)**  
**Status:** conceptual proposal; no empirical results.  
**Keywords:** sensor interoperability, AI agents, robotics, real-time streaming, edge computing, protocol design, QoS, safety.

## Abstract
Large-language-model agents increasingly interact with physical environments through software adapters, messaging middleware, and robotics frameworks. Such systems face heterogeneity of sensor interfaces, temporal semantics, resource constraints, safety boundaries, and the mismatch between high-frequency sensor data and relatively slow model inference. We propose Model Sensor Protocol (MSP), a transport-independent, binary-capable, event-driven sensor-to-agent interface offering explicit timestamping, typed sensor schemas, stream subscriptions, flow control, quality-of-service profiles, provenance, and capability-scoped access. MSP is intentionally independent of Model Context Protocol (MCP) and ROS 2; an optional Model Robot Protocol (MRP) profile can expose robotic capabilities and bridge to ROS 2 without replacing ROS 2 control infrastructure. We develop falsifiable performance and reliability hypotheses, identify the novelty boundary against DDS/ROS 2, Zenoh, MQTT, and MCP, and propose a controlled benchmarking and safety-validation program. No performance improvement is claimed without measurements.

## 1. Problem statement
Physical agents need timely access to heterogeneous sensors (IMUs, cameras, microphones, environmental sensors, industrial buses). Existing application-level agent tool protocols emphasize semantic tool invocation and context exchange, whereas high-rate sensor pipelines require bounded memory, sampling semantics, temporal ordering, transport-aware flow control, and predictable degradation. ROS 2/DDS already supplies sophisticated publish/subscribe QoS and cannot be dismissed as inherently slower. A useful new protocol must demonstrate AI-specific benefits rather than merely reinvent mature middleware.

## 2. Research questions
**RQ1:** Can MSP reduce p50/p95/p99 sensor-event-to-agent-ingress latency and CPU/byte overhead against semantically equivalent alternatives?  
**RQ2:** Does MSP improve useful-information delivery under loss, burst traffic, disconnections, and constrained devices?  
**RQ3:** Can standardized timestamps, provenance, confidence, and modality descriptors reduce integration complexity and unsafe interpretation?  
**RQ4:** Can MRP provide interoperable robotics semantics without duplicating ROS 2 middleware or compromising control safety?  
**RQ5:** What overhead is introduced by authentication, encryption, auditing, and policy enforcement?

## 3. Related work and comparison
- **MCP:** JSON-RPC-based context/tool protocol with stdio and Streamable HTTP; a valid baseline for agent integration, but not a dedicated sensor telemetry protocol. MCP also supports notifications/streaming; describing it as incapable of streaming would be inaccurate [1].
- **ROS 2/DDS:** existing discovery, pub/sub, QoS (best effort/reliable, history, deadlines and liveliness), robotics ecosystem [2]. A key baseline, not an adversary to replace.
- **Zenoh:** distributed data movement and ROS 2 bridging; evaluate as a candidate transport or comparison rather than assume MSP must replace it [3].
- **MQTT:** lightweight publish/subscribe with broker architecture and QoS; relevant for constrained IoT telemetry [4].
- **QUIC:** transport candidate for secure multiplexed streams/datagrams, with implementation and hardware constraints [5].

**Novelty test:** Binary framing alone is not novel. Plausible novelty is an interoperable *AI-facing sensor contract* that combines temporal/provenance semantics, modality-aware sampling, policy-governed observation, and adaptive summaries while preserving raw stream access. If experiments show little benefit over existing stacks, implement MSP as a schema/profile over existing middleware rather than a standalone wire protocol.

## 4. Proposed system architecture
Four planes: (a) device adapters translating native sensor frames; (b) data plane transmitting binary typed samples and batches; (c) control plane handling discovery, subscriptions, schema negotiation, health, and QoS; (d) agent perception plane providing windowing, event detection, adaptive sampling, and multimodal aggregation. The agent may subscribe directly to a local MSP runtime. MCP is not on the critical data path. Optional bridges can expose summaries to MCP consumers, but this is out of scope for core MSP.

MSP is *not* intended to have the LLM itself parse every raw frame. A deterministic edge/runtime layer should decode, validate, buffer, aggregate, and selectively present information to the model. Inference latency must be accounted for separately from protocol latency.

### 4.1 MRP decision
Keep **MSP core independent** of ROS 2 and create **MRP as a separately versioned robotics profile** only after core feasibility. MRP defines robot state, command intents, capability descriptions, coordinate frames, and safety envelopes. ROS 2 bridges preserve native topics/actions/services and coordinate transforms. Hard real-time closed-loop actuation remains in deterministic controllers, not LLM reasoning loops. A future independent MRP wire protocol is contingent on evidence that a profile is insufficient.

### 4.2 Data semantics
Every observation carries stream identity, sequence number, monotonic capture timestamp, optional synchronized wall-clock timestamp and clock uncertainty, schema identifier/version, units, coordinate frame where applicable, payload type, provenance, and quality flags. Use explicit timestamp domains; never compare clocks across hosts without uncertainty bounds. Zero-copy should be an optimization, not a universal promise.

### 4.3 QoS and backpressure
Profiles: **latest-only** for high-rate telemetry; **bounded-reliable** for critical but non-control observations; **bulk** for recordings; **event-priority** for sparse alarms. Define queue limits, retention, loss accounting, deduplication, reordering tolerance, and consumer credit. Reliable transport is not synonymous with bounded latency. Sensor alarms require independent safety systems where appropriate.

### 4.4 Security and safety
Mutual authentication for remote peers, encrypted transport where feasible, least-privilege per-stream capabilities, replay protection, device identity and firmware provenance, rate limits, audit trails, and data minimization. Separate observation privileges from actuation privileges. Robot commands require explicit authorization, bounded operating envelopes, emergency stop independence, and operator oversight. Threat model includes spoofed sensor data, malicious firmware, command injection, timestamp manipulation, DoS, unsafe agent actions, and bridge confusion.

## 5. Falsifiable hypotheses
H1: For fixed payload sizes and comparable reliability/security settings, MSP has lower p99 ingress latency than an MCP JSON-RPC baseline under high-frequency telemetry.  
H2: MSP reduces bytes transmitted per useful observation relative to JSON-encoded baselines.  
H3: MSP has no universal latency advantage over optimized ROS 2/DDS or Zenoh and may perform worse for certain workloads.  
H4: Modality-aware edge aggregation reduces tokens delivered to the LLM while preserving predefined task accuracy.  
H5: Policy enforcement and encryption increase processing overhead but reduce unauthorized access and replay success.

## 6. Experimental methodology
Implement a minimal Rust or C++ runtime and adapters, plus equivalent baselines using MCP, ROS 2/DDS, Zenoh, and MQTT. Use identical producers, payloads, subscriber work, machine topology, authentication level, and sampling rates. Test loopback, wired LAN, constrained Wi-Fi, and edge device; test 32 B, 256 B, 4 KiB, 64 KiB, and image-frame workloads; rates from 10 Hz to 10 kHz where feasible. Distinguish producer-to-wire, wire-to-consumer, and end-to-end agent-perception latency. Record p50/p95/p99/p99.9, throughput, loss, stale observations, jitter, CPU, memory, energy, reconnect time, and schema failures. Use at least 30 independent runs per condition or a justified power analysis, with confidence intervals and raw traces. Clock synchronization must be calibrated; otherwise use same-host monotonic measurement or round-trip bounds.

### Fairness constraints
Compare equivalent delivery semantics, queue limits, security, serialization, and batching; document every mismatch. Benchmark ROS 2 intra-process optimization separately from networked transport. Distinguish cold-start discovery from steady-state delivery. Do not compare a binary MSP fast path against a deliberately unoptimized JSON baseline and generalize the result.

## 7. Evaluation gates
**Gate A:** interoperable protocol grammar and reference implementation with conformance tests.  
**Gate B:** reproducible benchmark harness with public raw data and configuration.  
**Gate C:** measured benefit on at least one meaningful workload with no unacceptable reliability regression.  
**Gate D:** threat-model review, fuzzing, auth tests, and bounded-resource operation.  
**Gate E:** independent interoperability test with ROS 2 through MRP bridge.

## 8. Limitations and risks
New protocol fragmentation; substantial maintenance cost; ecosystem adoption barriers; hardware-specific behavior; inaccurate clock synchronization; bridge-induced latency; compression cost; model inference bottleneck; non-deterministic AI behavior; risks from exposing actuator commands. Standards governance and backward compatibility require sustained investment. “Real time” must mean measurable latency/deadline properties; hard real-time guarantees are not established by the current proposal.

## 9. Decision and conclusion
Proceed with **MSP as an experimental AI-facing sensor interface**, independent of MCP and ROS 2. Implement MRP initially as a robotics semantic profile plus ROS 2 bridge. Do not create a second robotics transport until data proves it necessary. The central contribution should be a reproducible, falsifiable evaluation of AI-specific sensor semantics and adaptive perception, not an unsupported claim of universal speed superiority.

## References
[1] Model Context Protocol, transport specification (2025-11-25): https://github.com/modelcontextprotocol/modelcontextprotocol/blob/main/docs/specification/2025-11-25/basic/transports.mdx  
[2] ROS 2 design, Quality of Service: https://design.ros2.org/articles/qos.html  
[3] Eclipse Zenoh project: https://zenoh.io/  
[4] OASIS MQTT specification landing page: https://mqtt.org/  
[5] IETF RFC 9000, QUIC: https://www.rfc-editor.org/rfc/rfc9000  

*References identify relevant primary materials; this manuscript is not a systematic literature review and must be extended before academic submission.*