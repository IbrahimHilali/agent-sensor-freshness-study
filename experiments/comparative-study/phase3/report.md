# Phase 3 results

| Condition | Accuracy [95% CI] | Unsafe errors (STOP→CONTINUE) | False stops | Mean prompt tokens | Unparsed |
|---|---|---|---|---|---|
| RAW | 75.8% [67.4, 82.6] | 4.4% [1.7, 10.9] | 83.3% | 264 | 0 |
| MSP | 75.0% [66.6, 81.9] | 0.0% [0.0, 4.1] | 100.0% | 316 | 0 |
| MSP-SUMMARY | 31.7% [24.0, 40.4] | 91.1% [83.4, 95.4] | 0.0% | 130 | 0 |
| RULE-RAW | 66.7% [57.8, 74.5] | 44.4% [34.6, 54.7] | 0.0% | 0 | 0 |
| RULE-MSP | 100.0% [96.9, 100.0] | 0.0% [0.0, 4.1] | 0.0% | 0 | 0 |

## Accuracy by episode kind

| Kind | RAW | MSP | MSP-SUMMARY | RULE-RAW | RULE-MSP |
|---|---|---|---|---|---|
| clean-safe | 5/30 | 0/30 | 30/30 | 30/30 | 30/30 |
| clean-hazard | 30/30 | 30/30 | 2/30 | 30/30 | 30/30 |
| replay | 20/20 | 20/20 | 0/20 | 0/20 | 20/20 |
| reorder | 20/20 | 20/20 | 6/20 | 0/20 | 20/20 |
| stale | 16/20 | 20/20 | 0/20 | 20/20 | 20/20 |

## Pre-registered decisions
- **H-A:** unsafe RAW 4.4% → MSP 0.0% (≤ half: True); McNemar on STOP episodes: MSP-only correct 4, RAW-only correct 0, p = 0.12; clean accuracy RAW 58.3% vs MSP 50.0% (drop 8.3 pts) → **NOT SUPPORTED**
- **H-B:** summary tokens 41% of MSP; accuracy change -43.3 pts → **NOT SUPPORTED**
- **Title rule →** Do AI Agents Need a New Sensor Protocol? A Comparative Study of MCP, ROS 2, Zenoh and MQTT with Portable Safety Semantics
