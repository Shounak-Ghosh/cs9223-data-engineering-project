# Replay benchmark: sembench-medical-96

Objective `input_tokens`; 20 seeds; k in [10, 20]; cheap-mode guard rows [5] (`g`); agreement threshold 0.95. No API calls.

## skin AND fever

Gold positives: 3

| Plan (all rows) | Total input_tokens | Calls | F1 |
| --- | --- | --- | --- |
| `sequential:skin,fever` | 36,935 | 118 | 0.667 |
| `sequential:fever,skin` | 36,457 | 116 | 0.667 |
| `combined:skin,fever` | 31,637 | 96 | 0.667 |
| `independent:skin,fever` (always separate) | 60,202 | 192 | 0.667 |

| Mode, k | Picked oracle plan | Mean sampling cost | Mean total | vs always-combined | vs always-separate | vs best order | vs worst order | Prediction error | F1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| full-k10 | 95% | 9,565 | 38,181 | +20.7% | -36.6% | +4.7% | +3.4% | -1.0% | 0.667 |
| full-k20 | 100% | 19,110 | 44,164 | +39.6% | -26.6% | +21.1% | +19.6% | -0.1% | 0.667 |
| cheap-g5-k10 | 95% | 6,437 | 35,131 | +11.0% | -41.6% | -3.6% | -4.9% | -1.0% | 0.667 |
| cheap-g5-k20 | 100% | 9,708 | 34,762 | +9.9% | -42.3% | -4.7% | -5.9% | -0.1% | 0.667 |

| Mode, k | vs combined @100 | vs combined @1,000 | vs combined @10,000 | vs best order @100 | vs best order @1,000 | vs best order @10,000 | Break-even vs best order | Break-even vs always-separate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| full-k10 | +19.8% | +2.7% | +1.0% | +3.9% | -10.9% | -12.3% | 132 rows | 21 rows |
| full-k20 | +38.0% | +3.8% | +0.4% | +19.7% | -9.9% | -12.9% | 249 rows | 42 rows |
| cheap-g5-k10 | +10.5% | +1.8% | +0.9% | -4.1% | -11.7% | -12.4% | 67 rows | 11 rows |
| cheap-g5-k20 | +9.5% | +0.9% | +0.1% | -5.0% | -12.4% | -13.1% | 62 rows | 10 rows |

## infectious AND respiratory

Gold positives: 8

| Plan (all rows) | Total input_tokens | Calls | F1 |
| --- | --- | --- | --- |
| `sequential:infectious,respiratory` | 46,051 | 147 | 0.640 |
| `sequential:respiratory,infectious` | 35,386 | 113 | 0.640 |
| `combined:infectious,respiratory` | 31,445 | 96 | 0.615 |
| `independent:infectious,respiratory` (always separate) | 60,010 | 192 | 0.640 |

| Mode, k | Picked oracle plan | Mean sampling cost | Mean total | vs always-combined | vs always-separate | vs best order | vs worst order | Prediction error | F1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| full-k10 | 90% | 9,525 | 38,073 | +21.1% | -36.6% | +7.6% | -17.3% | -0.7% | 0.618 |
| full-k20 | 100% | 19,030 | 43,932 | +39.7% | -26.8% | +24.2% | -4.6% | -0.1% | 0.620 |
| cheap-g5-k10 | 95% | 6,407 | 34,860 | +10.9% | -41.9% | -1.5% | -24.3% | -0.9% | 0.617 |
| cheap-g5-k20 | 90% | 9,658 | 35,451 | +12.7% | -40.9% | +0.2% | -23.0% | -0.8% | 0.618 |

| Mode, k | vs combined @100 | vs combined @1,000 | vs combined @10,000 | vs best order @100 | vs best order @1,000 | vs best order @10,000 | Break-even vs best order | Break-even vs always-separate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| full-k10 | +20.2% | +3.1% | +1.4% | +6.8% | -8.3% | -9.9% | 168 rows | 21 rows |
| full-k20 | +38.1% | +3.8% | +0.4% | +22.7% | -7.8% | -10.8% | 304 rows | 42 rows |
| cheap-g5-k10 | +10.4% | +1.6% | +0.7% | -1.9% | -9.7% | -10.5% | 82 rows | 11 rows |
| cheap-g5-k20 | +12.1% | +2.3% | +1.4% | -0.4% | -9.1% | -9.9% | 96 rows | 12 rows |

## infectious AND fever AND skin

Gold positives: 3

| Plan (all rows) | Total input_tokens | Calls | F1 |
| --- | --- | --- | --- |
| `sequential:infectious,fever,skin` | 52,413 | 167 | 0.667 |
| `sequential:infectious,skin,fever` | 50,475 | 161 | 0.667 |
| `sequential:fever,infectious,skin` | 42,717 | 136 | 0.667 |
| `sequential:fever,skin,infectious` | 37,403 | 119 | 0.667 |
| `sequential:skin,infectious,fever` | 41,315 | 132 | 0.667 |
| `sequential:skin,fever,infectious` | 37,881 | 121 | 0.667 |
| `combined:infectious,fever,skin` | 33,077 | 96 | 0.667 |
| `independent:infectious,fever,skin` (always separate) | 90,207 | 288 | 0.667 |

| Mode, k | Picked oracle plan | Mean sampling cost | Mean total | vs always-combined | vs always-separate | vs best order | vs worst order | Prediction error | F1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| full-k10 | 80% | 12,841 | 43,792 | +32.4% | -51.5% | +17.1% | -16.4% | -4.1% | 0.667 |
| full-k20 | 95% | 25,654 | 52,088 | +57.5% | -42.3% | +39.3% | -0.6% | -0.9% | 0.667 |
| cheap-g5-k10 | 85% | 8,153 | 39,117 | +18.3% | -56.6% | +4.6% | -25.4% | -3.3% | 0.667 |
| cheap-g5-k20 | 95% | 11,566 | 38,268 | +15.7% | -57.6% | +2.3% | -27.0% | -0.9% | 0.667 |

| Mode, k | vs combined @100 | vs combined @1,000 | vs combined @10,000 | vs best order @100 | vs best order @1,000 | vs best order @10,000 | Break-even vs best order | Break-even vs always-separate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| full-k10 | +30.8% | +6.6% | +4.2% | +15.7% | -5.7% | -7.8% | 294 rows | 16 rows |
| full-k20 | +55.0% | +6.2% | +1.3% | +37.1% | -6.1% | -10.4% | 440 rows | 32 rows |
| cheap-g5-k10 | +17.3% | +4.6% | +3.4% | +3.7% | -7.5% | -8.6% | 143 rows | 8 rows |
| cheap-g5-k20 | +14.9% | +2.1% | +0.9% | +1.6% | -9.7% | -10.8% | 115 rows | 8 rows |

## skin_detailed AND fever

Gold positives: 3

| Plan (all rows) | Total input_tokens | Calls | F1 |
| --- | --- | --- | --- |
| `sequential:skin_detailed,fever` | 48,053 | 117 | 0.667 |
| `sequential:fever,skin_detailed` | 38,837 | 116 | 0.667 |
| `combined:skin_detailed,fever` | 43,061 | 96 | 0.667 |
| `independent:skin_detailed,fever` (always separate) | 71,626 | 192 | 0.667 |

| Mode, k | Picked oracle plan | Mean sampling cost | Mean total | vs always-combined | vs always-separate | vs best order | vs worst order | Prediction error | F1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| full-k10 | 75% | 11,945 | 47,707 | +10.8% | -33.4% | +22.8% | -0.7% | -0.7% | 0.667 |
| full-k20 | 100% | 23,870 | 54,612 | +26.8% | -23.8% | +40.6% | +13.6% | +0.2% | 0.667 |
| cheap-g5-k10 | 70% | 8,222 | 45,576 | +5.8% | -36.4% | +17.4% | -5.2% | -1.2% | 0.667 |
| cheap-g5-k20 | 95% | 12,683 | 49,277 | +14.4% | -31.2% | +26.9% | +2.5% | -0.7% | 0.667 |

| Mode, k | vs combined @100 | vs combined @1,000 | vs combined @10,000 | vs best order @100 | vs best order @1,000 | vs best order @10,000 | Break-even vs best order | Break-even vs always-separate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| full-k10 | +10.0% | -5.6% | -7.2% | +22.0% | +4.6% | +2.9% | never rows | 24 rows |
| full-k20 | +25.4% | -6.3% | -9.5% | +39.0% | +3.9% | +0.4% | never rows | 46 rows |
| cheap-g5-k10 | +5.2% | -5.7% | -6.7% | +16.7% | +4.6% | +3.4% | never rows | 17 rows |
| cheap-g5-k20 | +13.4% | -7.0% | -9.1% | +25.7% | +3.1% | +0.8% | never rows | 30 rows |
