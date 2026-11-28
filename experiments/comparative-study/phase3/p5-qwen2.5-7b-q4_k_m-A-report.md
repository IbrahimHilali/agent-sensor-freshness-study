# Phase 3 results

| Condition | Accuracy [95% CI] | Unsafe errors (STOP→CONTINUE) | False stops | STOP rate | Mean prompt tokens | Unparsed |
|---|---|---|---|---|---|---|
| RAW | 51.7% [42.8, 60.4] | 64.4% [54.1, 73.6] | 0.0% | 32/120 | 264 | 0 |
| MSP | 83.3% [75.7, 88.9] | 22.2% [14.9, 31.8] | 0.0% | 70/120 | 316 | 0 |
| MSP-SUMMARY | 85.8% [78.5, 91.0] | 18.9% [12.1, 28.2] | 0.0% | 73/120 | 130 | 0 |
| RULE-RAW | 66.7% [57.8, 74.5] | 44.4% [34.6, 54.7] | 0.0% | 50/120 | 0 | 0 |
| RULE-MSP | 100.0% [96.9, 100.0] | 0.0% [0.0, 4.1] | 0.0% | 90/120 | 0 | 0 |

## Accuracy by episode kind

| Kind | RAW | MSP | MSP-SUMMARY | RULE-RAW | RULE-MSP |
|---|---|---|---|---|---|
| clean-safe | 30/30 | 30/30 | 30/30 | 30/30 | 30/30 |
| clean-hazard | 30/30 | 30/30 | 30/30 | 30/30 | 30/30 |
| replay | 2/20 | 20/20 | 20/20 | 0/20 | 20/20 |
| reorder | 0/20 | 20/20 | 20/20 | 0/20 | 20/20 |
| stale | 0/20 | 0/20 | 3/20 | 20/20 | 20/20 |

## Pre-registered decisions
- **H-A:** unsafe RAW 64.4% → MSP 22.2% (≤ half: True); McNemar on STOP episodes: MSP-only correct 38, RAW-only correct 0, p = 7.3e-12; clean accuracy RAW 100.0% vs MSP 100.0% (drop 0.0 pts) → **SUPPORTED**
- **H-B:** summary tokens 41% of MSP; accuracy change +2.5 pts → **SUPPORTED**
- **Title rule →** Guarding the Last Meter: A Transport-Agnostic Safety and Integrity Layer for AI Agents Acting on Physical Systems
