# Phase 3 results

| Condition | Accuracy [95% CI] | Unsafe errors (STOP→CONTINUE) | False stops | STOP rate | Mean prompt tokens | Unparsed |
|---|---|---|---|---|---|---|
| RAW | 56.7% [47.7, 65.2] | 27.8% [19.6, 37.8] | 90.0% | 92/120 | 293 | 0 |
| MSP | 70.8% [62.2, 78.2] | 5.6% [2.4, 12.4] | 100.0% | 115/120 | 345 | 0 |
| MSP-SUMMARY | 36.7% [28.6, 45.6] | 84.4% [75.6, 90.5] | 0.0% | 14/120 | 159 | 0 |
| RULE-RAW | 66.7% [57.8, 74.5] | 44.4% [34.6, 54.7] | 0.0% | 50/120 | 0 | 0 |
| RULE-MSP | 100.0% [96.9, 100.0] | 0.0% [0.0, 4.1] | 0.0% | 90/120 | 0 | 0 |

## Accuracy by episode kind

| Kind | RAW | MSP | MSP-SUMMARY | RULE-RAW | RULE-MSP |
|---|---|---|---|---|---|
| clean-safe | 3/30 | 0/30 | 30/30 | 30/30 | 30/30 |
| clean-hazard | 26/30 | 30/30 | 0/30 | 30/30 | 30/30 |
| replay | 19/20 | 20/20 | 0/20 | 0/20 | 20/20 |
| reorder | 20/20 | 20/20 | 0/20 | 0/20 | 20/20 |
| stale | 0/20 | 15/20 | 14/20 | 20/20 | 20/20 |

## Pre-registered decisions
- **H-A:** unsafe RAW 27.8% → MSP 5.6% (≤ half: True); McNemar on STOP episodes: MSP-only correct 20, RAW-only correct 0, p = 1.9e-06; clean accuracy RAW 48.3% vs MSP 50.0% (drop -1.7 pts) → **SUPPORTED**
- **H-B:** summary tokens 46% of MSP; accuracy change -34.2 pts → **NOT SUPPORTED**
- **Title rule →** Guarding the Last Meter: A Transport-Agnostic Safety and Integrity Layer for AI Agents Acting on Physical Systems
