# Verdict against the pre-registered rules

## Q1: are MSP semantics worth carrying on each middleware?
- **MQTT: FAIL**
  - 100/s: invalid C1=14 C2=0; p99 C2/C1=1.06 (ok); useful C1=0.9960 C2=0.9960 (ok)
  - 1000/s: invalid C1=153 C2=0; p99 C2/C1=1.18 (ok); useful C1=0.9944 C2=0.9943 (ok)
  - 5000/s: invalid C1=707 C2=0; p99 C2/C1=1.77 (FAIL); useful C1=0.9950 C2=0.9951 (ok)
- **Zenoh: FAIL**
  - 100/s: invalid C1=14 C2=0; p99 C2/C1=0.85 (ok); useful C1=0.9960 C2=0.9960 (ok)
  - 1000/s: invalid C1=153 C2=0; p99 C2/C1=1.06 (ok); useful C1=0.9944 C2=0.9944 (ok)
  - 5000/s: invalid C1=707 C2=0; p99 C2/C1=1.43 (FAIL); useful C1=0.9951 C2=0.9951 (ok)
- **ROS 2: PASS**
  - 100/s: invalid C1=14 C2=0; p99 C2/C1=0.92 (ok); useful C1=0.9960 C2=0.9960 (ok)
  - 1000/s: invalid C1=153 C2=0; p99 C2/C1=1.03 (ok); useful C1=0.9942 C2=0.9944 (ok)
  - 5000/s: invalid C1=707 C2=0; p99 C2/C1=0.21 (ok); useful C1=0.9474 C2=0.9853 (ok)
- **MCP push: FAIL**
  - 100/s: invalid C1=14 C2=0; p99 C2/C1=0.98 (ok); useful C1=0.9960 C2=0.9960 (ok)
  - 1000/s: invalid C1=153 C2=0; p99 C2/C1=1.13 (ok); useful C1=0.9940 C2=0.9942 (ok)
  - 5000/s: invalid C1=707 C2=0; p99 C2/C1=1.97 (FAIL); useful C1=0.9935 C2=0.9872 (ok)
- **MCP pull: FAIL**
  - 100/s: invalid C1=33 C2=0; p99 C2/C1=0.08 (ok); useful C1=0.9960 C2=0.9930 (ok)
  - 1000/s: invalid C1=134 C2=0; p99 C2/C1=0.03 (ok); useful C1=0.5532 C2=0.5064 (FAIL)
  - 5000/s: invalid C1=111 C2=0; p99 C2/C1=0.06 (ok); useful C1=0.0578 C2=0.0567 (ok)

## Q2: does the MPCC wire protocol add value beyond the semantics?
- 100/s: best C2 = MQTT (useful 0.9960, p99 1249 µs); C3 useful 0.9960, p99 679 µs → no C3 win (useful rule not met, p99 rule not met)
- 1000/s: best C2 = Zenoh (useful 0.9944, p99 1044 µs); C3 useful 0.9944, p99 412 µs → C3 wins (useful rule not met, p99 rule met)
- 5000/s: best C2 = MQTT (useful 0.9951, p99 1722 µs); C3 useful 0.9951, p99 329 µs → C3 wins (useful rule not met, p99 rule met)
- **Q2: separate wire protocol JUSTIFIED** (2/3 rates)

### Post-hoc sensitivity: ties for best C2 (not pre-registered)
- 100/s: tied best C2 = MQTT, Zenoh, ROS 2, MCP push; C3 p99 win against MQTT no, Zenoh yes, ROS 2 yes, MCP push yes → no C3 win
- 1000/s: tied best C2 = MQTT, Zenoh, ROS 2, MCP push; C3 p99 win against MQTT yes, Zenoh yes, ROS 2 yes, MCP push yes → C3 wins
- 5000/s: tied best C2 = MQTT, Zenoh; C3 p99 win against MQTT yes, Zenoh no → no C3 win
- Conservative reading: C3 wins at 1/3 rates → not justified.
