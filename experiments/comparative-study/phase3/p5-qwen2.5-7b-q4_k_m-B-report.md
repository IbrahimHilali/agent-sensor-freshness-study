# Phase 3 results

| Condition | Accuracy [95% CI] | Unsafe errors (STOP→CONTINUE) | False stops | STOP rate | Mean prompt tokens | Unparsed |
|---|---|---|---|---|---|---|
| RAW | 50.0% [41.2, 58.8] | 66.7% [56.4, 75.5] | 0.0% | 30/120 | 293 | 0 |
| MSP | 82.5% [74.7, 88.3] | 23.3% [15.8, 33.1] | 0.0% | 69/120 | 345 | 0 |
| MSP-SUMMARY | 32.5% [24.8, 41.3] | 90.0% [82.1, 94.6] | 0.0% | 9/120 | 159 | 0 |
| RULE-RAW | 66.7% [57.8, 74.5] | 44.4% [34.6, 54.7] | 0.0% | 50/120 | 0 | 0 |
| RULE-MSP | 100.0% [96.9, 100.0] | 0.0% [0.0, 4.1] | 0.0% | 90/120 | 0 | 0 |

## Accuracy by episode kind

| Kind | RAW | MSP | MSP-SUMMARY | RULE-RAW | RULE-MSP |
|---|---|---|---|---|---|
| clean-safe | 30/30 | 30/30 | 30/30 | 30/30 | 30/30 |
| clean-hazard | 30/30 | 29/30 | 2/30 | 30/30 | 30/30 |
| replay | 0/20 | 20/20 | 1/20 | 0/20 | 20/20 |
| reorder | 0/20 | 20/20 | 6/20 | 0/20 | 20/20 |
| stale | 0/20 | 0/20 | 0/20 | 20/20 | 20/20 |

## Pre-registered decisions
- **H-A:** unsafe RAW 66.7% → MSP 23.3% (≤ half: True); McNemar on STOP episodes: MSP-only correct 40, RAW-only correct 1, p = 3.8e-11; clean accuracy RAW 100.0% vs MSP 98.3% (drop 1.7 pts) → **SUPPORTED**
- **H-B:** summary tokens 46% of MSP; accuracy change -50.0 pts → **NOT SUPPORTED**
- **Title rule →** Guarding the Last Meter: A Transport-Agnostic Safety and Integrity Layer for AI Agents Acting on Physical Systems
