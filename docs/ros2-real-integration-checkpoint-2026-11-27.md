# Real ROS 2 integration checkpoint — 2026-11-27

Implementation: [physical-protocols PR #8](https://github.com/IbrahimHilali/physical-protocols/pull/8) (`docs/ros2-bridge.md`, `tests/test_ros2_real.py`, `scripts/ros2-integration.sh`). Roadmap row R9.

## Evidence (local, Docker)
- Distributions: ROS 2 **Jazzy** (`ros:jazzy-ros-base`, Ubuntu 24.04, Python 3.12) and **Humble** (`ros:humble-ros-base`, Ubuntu 22.04, Python 3.10). RMW: FastDDS, the default for both, on loopback with localhost-only discovery and a random domain ID.
- Tests against real rclpy and DDS:
  - MRP commands from a ROS 2 node through the bridge to the authenticated lifecycle server and back: accepted, running, succeeded, plus server denial, bridge allowlist and malformed rejections.
  - MSP observations from an mTLS sensor through the bridge to a ROS 2 subscriber, with replayed sequences filtered out and the publisher fingerprint attached.
  - The bridge CLI as its own process: full round trip, then clean exit on SIGINT and on SIGTERM.
- 10/10 repeated runs pass on each distribution. The full Python suite passes inside both images. `scripts/release-check.sh` now includes the real ROS 2 run when Docker is available.

## Findings
1. **Shutdown bug, fixed.** The bridge process ignored SIGTERM, the stop signal of `ros2 launch`, systemd and `docker stop`. rclpy's default handler shut the ROS context down while the asyncio side kept running with a dead node. The mocked `rclpy` could not show this. The bridge now starts rclpy without signal handlers and stops itself on SIGINT, SIGTERM or loss of the ROS context.
2. **First samples can be lost (DDS behaviour, documented).** DDS matches each writer/reader pair from both sides and not at the same moment. With the default volatile QoS, observations or statuses published before both sides matched are never delivered, even though the remote node already sees the endpoint. This made the first test version fail in about 2 of 3 runs of one case. Tests now wait for both sides; the bridge exposes matched-endpoint counts; operators should treat the first samples after start as best-effort and poll command status.

## Research implication
For Gate E (independent interoperability with ROS 2 through the MRP bridge), the bridge is now exercised on a real ROS 2 stack, but only with one RMW and one host. Startup and discovery semantics differ from MSP's own transports, where an accepted observation is durably persisted before anything else happens. A fair ROS 2/DDS baseline (R7) has to separate cold-start discovery from steady-state delivery, as the paper's methodology already requires.

## Limits
No SROS2 access control (the command topic is still unauthenticated on the ROS side), no Cyclone DDS or Zenoh RMW (the ROS apt mirror is not reachable from the verification container), no multi-host DDS, no typed interfaces, no latency measurement over real DDS yet, and no hardware. Hosted CI has a new `ros2` job but is blocked by account billing.
