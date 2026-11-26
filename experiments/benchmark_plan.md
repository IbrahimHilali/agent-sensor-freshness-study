# MSP benchmark protocol

## Baselines
MSP reference, MCP stdio/Streamable HTTP (where relevant), ROS 2/DDS, Zenoh, MQTT. State exact versions, QoS, serialization, TLS, queue bounds, transport and host topology.

## Workloads
IMU 32–256 B @ 100–1000 Hz; environmental 32–256 B @ 1–10 Hz; audio chunks 4 KiB; image frames 64 KiB+; 100 concurrent streams; burst and drop/reconnect conditions. Tune workload to hardware and document limits.

## Metrics
p50/p95/p99/p99.9 capture-to-ingress latency, jitter, useful-event throughput, missing/stale samples, bytes/observation, CPU, RSS, energy if measured, reconnection, startup, token count and downstream task accuracy.

## Reproducibility
Version-pinned containers where feasible; CPU governor and thermal readings; raw CSV/Parquet traces; 30 repeats or justified alternative; bootstrapped 95% confidence intervals; all scripts and configs public. Measure clock uncertainty; never report one-way latency without defensible synchronization.

## Acceptance
Publish negative results. MSP is retained as a standalone wire protocol only if it demonstrates a measurable advantage in a relevant workload or novel functionality that existing stacks cannot achieve at comparable complexity.