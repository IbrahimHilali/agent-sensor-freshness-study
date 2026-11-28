# Phase 4 verdict (native-message baseline)

- Zenoh 1000/s: N invalid 0, useful N 99.44% vs C2 99.44%, p99 N 0.739 ms vs C2 0.890 ms (ratio 0.83), N/C1 p99 0.87, C2/C1 p99 1.05 → frame not needed
  - C1: useful 99.44% [99.42, 99.44], p50 0.295 ms, p99 0.851 ms [0.600, 1.132], invalid 765, runs p99 [1.13, 0.6, 0.77, 1.06, 0.85], n=5
  - N: useful 99.44% [99.37, 99.44], p50 0.305 ms, p99 0.739 ms [0.611, 0.960], invalid 0, runs p99 [0.74, 0.93, 0.61, 0.67, 0.96], n=5
  - C2: useful 99.44% [99.42, 99.44], p50 0.325 ms, p99 0.890 ms [0.745, 1.486], invalid 0, runs p99 [0.74, 0.78, 1.49, 1.3, 0.89], n=5
- Zenoh 5000/s: N invalid 0, useful N 99.51% vs C2 99.51%, p99 N 0.476 ms vs C2 0.589 ms (ratio 0.81), N/C1 p99 1.04, C2/C1 p99 1.28 → frame not needed
  - C1: useful 99.51% [99.48, 99.51], p50 0.090 ms, p99 0.459 ms [0.406, 0.636], invalid 3535, runs p99 [0.54, 0.41, 0.46, 0.64, 0.45], n=5
  - N: useful 99.51% [99.46, 99.51], p50 0.093 ms, p99 0.476 ms [0.369, 0.601], invalid 0, runs p99 [0.47, 0.48, 0.6, 0.37, 0.48], n=5
  - C2: useful 99.51% [99.49, 99.51], p50 0.103 ms, p99 0.589 ms [0.515, 0.724], invalid 0, runs p99 [0.69, 0.59, 0.52, 0.58, 0.72], n=5
- **Zenoh: custom frame NOT needed for the benefit**

- MQTT 1000/s: N invalid 0, useful N 99.43% vs C2 99.44%, p99 N 1.158 ms vs C2 0.932 ms (ratio 1.24), N/C1 p99 1.72, C2/C1 p99 1.38 → frame not needed
  - C1: useful 99.44% [98.25, 99.44], p50 0.316 ms, p99 0.675 ms [0.638, 15.299], invalid 765, runs p99 [0.64, 0.67, 0.64, 1.01, 15.3], n=5
  - N: useful 99.43% [98.82, 99.44], p50 0.347 ms, p99 1.158 ms [1.035, 3.296], invalid 0, runs p99 [1.45, 1.06, 1.04, 3.3, 1.16], n=5
  - C2: useful 99.44% [99.44, 99.44], p50 0.347 ms, p99 0.932 ms [0.705, 1.425], invalid 0, runs p99 [0.93, 0.7, 1.23, 0.85, 1.42], n=5
- MQTT 5000/s: N invalid 0, useful N 99.51% vs C2 99.50%, p99 N 1.308 ms vs C2 1.322 ms (ratio 0.99), N/C1 p99 1.15, C2/C1 p99 1.16 → frame not needed
  - C1: useful 99.49% [99.45, 99.51], p50 0.117 ms, p99 1.142 ms [0.797, 1.640], invalid 3535, runs p99 [1.54, 1.12, 0.8, 1.14, 1.64], n=5
  - N: useful 99.51% [99.44, 99.51], p50 0.125 ms, p99 1.308 ms [0.880, 2.416], invalid 0, runs p99 [2.42, 1.31, 0.88, 1.25, 2.11], n=5
  - C2: useful 99.50% [98.26, 99.51], p50 0.129 ms, p99 1.322 ms [0.822, 14.747], invalid 0, runs p99 [1.78, 14.75, 0.82, 1.01, 1.32], n=5
- **MQTT: custom frame NOT needed for the benefit**

