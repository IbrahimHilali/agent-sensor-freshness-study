# Phase 2 verdict against the pre-registered rules

## Plain
- 1000/s: best C2 (tied) = MQTT, Zenoh; vs MQTT: win (useful no, p99 met); vs Zenoh: win (useful no, p99 met) → C3 wins
  - MQTT: useful 99.39% [98.51, 99.44], p50 0.38 ms, p99 1.40 ms [1.34, 9.95], not received 0, invalid 0, n=5
  - Zenoh: useful 99.36% [99.07, 99.43], p50 0.34 ms, p99 1.13 ms [0.79, 4.02], not received 0, invalid 0, n=5
  - ROS 2: useful 99.22% [99.11, 99.44], p50 0.38 ms, p99 1.23 ms [1.12, 3.24], not received 0, invalid 0, n=5
  - MPCC: useful 99.43% [99.35, 99.44], p50 0.21 ms, p99 0.50 ms [0.43, 0.76], not received 0, invalid 0, n=5
- 5000/s: best C2 (tied) = Zenoh; vs Zenoh: no win (useful no, p99 no) → no C3 win
  - MQTT: useful 99.35% [97.10, 99.51], p50 0.13 ms, p99 3.81 ms [1.26, 35.10], not received 0, invalid 0, n=5
  - Zenoh: useful 99.51% [99.22, 99.51], p50 0.11 ms, p99 0.70 ms [0.55, 1.54], not received 0, invalid 0, n=5
  - ROS 2: useful 95.49% [87.15, 97.22], p50 0.16 ms, p99 27.53 ms [21.35, 79.85], not received 0, invalid 0, n=5
  - MPCC: useful 99.51% [98.96, 99.51], p50 0.06 ms, p99 0.29 ms [0.23, 1.23], not received 0, invalid 0, n=5
- **Plain: no C3 win**

## Mutual TLS / SROS2
- 1000/s: best C2 (tied) = MQTT, Zenoh; vs MQTT: win (useful no, p99 met); vs Zenoh: no win (useful no, p99 no) → no C3 win
  - MQTT: useful 99.44% [98.90, 99.44], p50 0.44 ms, p99 1.95 ms [1.33, 3.01], not received 0, invalid 0, n=5
  - Zenoh: useful 99.44% [98.88, 99.44], p50 0.34 ms, p99 1.16 ms [0.72, 3.56], not received 0, invalid 0, n=5
  - ROS 2: useful 99.33% [98.59, 99.44], p50 0.53 ms, p99 1.67 ms [1.58, 2.69], not received 0, invalid 0, n=5
  - MPCC: useful 99.44% [99.28, 99.44], p50 0.22 ms, p99 0.70 ms [0.49, 0.78], not received 0, invalid 0, n=5
- 5000/s: best C2 (tied) = Zenoh; vs Zenoh: no win (useful no, p99 no) → no C3 win
  - MQTT: useful 99.30% [98.05, 99.48], p50 0.14 ms, p99 5.09 ms [2.45, 15.37], not received 0, invalid 0, n=5
  - Zenoh: useful 99.46% [99.07, 99.51], p50 0.10 ms, p99 0.68 ms [0.49, 2.53], not received 0, invalid 0, n=5
  - ROS 2: useful 96.86% [87.70, 99.14], p50 0.24 ms, p99 13.79 ms [8.57, 113.19], not received 0, invalid 0, n=5
  - MPCC: useful 99.50% [99.40, 99.51], p50 0.07 ms, p99 0.38 ms [0.32, 0.52], not received 0, invalid 0, n=5
- **Mutual TLS / SROS2: no C3 win**

## 3 subscribers
- 1000/s: best C2 (tied) = MQTT, Zenoh, ROS 2; vs MQTT: no win (useful no, p99 no); vs Zenoh: no win (useful no, p99 no); vs ROS 2: no win (useful no, p99 no) → no C3 win
  - MQTT: useful 99.41% [99.20, 99.44], p50 0.40 ms, p99 1.72 ms [1.39, 2.73], not received 0, invalid 0, n=5
  - Zenoh: useful 99.42% [98.92, 99.44], p50 0.33 ms, p99 1.07 ms [0.68, 2.01], not received 0, invalid 0, n=5
  - ROS 2: useful 99.43% [97.03, 99.44], p50 0.40 ms, p99 1.43 ms [1.15, 105.30], not received 0, invalid 0, n=5
  - MPCC: useful 99.42% [99.34, 99.44], p50 0.25 ms, p99 0.60 ms [0.46, 1.54], not received 0, invalid 0, n=5
- 5000/s: best C2 (tied) = Zenoh; vs Zenoh: win (useful no, p99 met) → C3 wins
  - MQTT: useful 98.92% [95.81, 99.49], p50 0.32 ms, p99 4.95 ms [1.98, 17.67], not received 0, invalid 0, n=5
  - Zenoh: useful 99.51% [99.49, 99.51], p50 0.17 ms, p99 0.74 ms [0.66, 1.97], not received 0, invalid 0, n=5
  - ROS 2: useful 76.04% [53.03, 81.23], p50 0.63 ms, p99 126.34 ms [49.72, 200.09], not received 0, invalid 0, n=5
  - MPCC: useful 99.51% [99.51, 99.51], p50 0.09 ms, p99 0.32 ms [0.28, 0.38], not received 0, invalid 0, n=5
- **3 subscribers: no C3 win**

## 1% packet loss
- 1000/s: best C2 (tied) = ROS 2; vs ROS 2: no win (useful no, p99 no) → no C3 win
  - MQTT: useful 18.95% [14.50, 21.11], p50 83.71 ms, p99 208.23 ms [206.74, 353.31], not received 0, invalid 0, n=5
  - Zenoh: useful 95.20% [90.02, 98.84], p50 0.36 ms, p99 158.17 ms [3.10, 1358.06], not received 0, invalid 0, n=5
  - ROS 2: useful 99.44% [98.98, 99.44], p50 0.41 ms, p99 1.70 ms [1.00, 3.10], not received 0, invalid 0, n=5
  - MPCC: useful 95.62% [93.59, 97.43], p50 0.23 ms, p99 153.38 ms [108.52, 174.53], not received 0, invalid 0, n=5
- 5000/s: best C2 (tied) = ROS 2; vs ROS 2: no win (useful no, p99 no) → no C3 win
  - MQTT: useful 9.00% [5.70, 10.94], p50 43.64 ms, p99 212.44 ms [92.85, 261.81], not received 474, invalid 0, n=5
  - Zenoh: useful 84.26% [77.03, 87.54], p50 0.11 ms, p99 194.50 ms [194.00, 546.74], not received 0, invalid 0, n=5
  - ROS 2: useful 94.69% [82.08, 97.56], p50 0.17 ms, p99 29.33 ms [22.01, 75.40], not received 0, invalid 0, n=5
  - MPCC: useful 80.80% [68.05, 86.57], p50 0.07 ms, p99 198.12 ms [190.40, 202.83], not received 0, invalid 0, n=5
- **1% packet loss: no C3 win**

## Q2 overall: C3 wins in 0/3 new conditions → **separate wire protocol NOT supported**

## Q3: cost of security (TLS or SROS2 vs plain), median ratio
- MQTT 1000/s: p50 ×1.14, p99 ×1.39, useful 99.39% → 99.44%
- MQTT 5000/s: p50 ×1.07, p99 ×1.33, useful 99.35% → 99.30%
- Zenoh 1000/s: p50 ×1.01, p99 ×1.02, useful 99.36% → 99.44%
- Zenoh 5000/s: p50 ×0.98, p99 ×0.97, useful 99.51% → 99.46%
- ROS 2 1000/s: p50 ×1.40, p99 ×1.36, useful 99.22% → 99.33%
- ROS 2 5000/s: p50 ×1.51, p99 ×0.50, useful 95.49% → 96.86%
- MPCC 1000/s: p50 ×1.05, p99 ×1.41, useful 99.43% → 99.44%
- MPCC 5000/s: p50 ×1.17, p99 ×1.33, useful 99.51% → 99.50%
