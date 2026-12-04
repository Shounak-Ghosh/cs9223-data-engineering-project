# Replay benchmark: goemotions

Objective `latency`; 20 seeds; k in [10, 20]; cheap-mode guard rows [3, 5, 10] (`g`); agreement threshold 0.95. No API calls.

## gratitude AND admiration

Gold positives: 0

| Plan (all rows) | Total latency | Calls | F1 |
| --- | --- | --- | --- |
| `sequential:gratitude,admiration` | 9 | 109 | 0.000 |
| `sequential:admiration,gratitude` | 11 | 124 | 0.000 |
| `combined:gratitude,admiration` | 8 | 100 | 0.000 |
| `independent:gratitude,admiration` (always separate) | 17 | 200 | 0.000 |

| Mode, k | Picked oracle plan | Mean sampling cost | Mean total | vs always-combined | vs always-separate | vs best order | vs worst order | Prediction error | F1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| full-k10 | 85% | 3 | 10 | +22.9% | -41.2% | +8.7% | -4.6% | -4.0% | 0.000 |
| full-k20 | 95% | 5 | 12 | +42.7% | -31.7% | +26.3% | +10.8% | -0.8% | 0.000 |
| cheap-g3-k10 | 70% | 1 | 9 | +12.0% | -46.4% | -0.9% | -13.1% | -7.4% | 0.000 |
| cheap-g3-k20 | 55% | 2 | 10 | +20.3% | -42.4% | +6.5% | -6.6% | -9.4% | 0.000 |
| cheap-g5-k10 | 80% | 2 | 9 | +14.6% | -45.1% | +1.4% | -11.0% | -5.7% | 0.000 |
| cheap-g5-k20 | 70% | 2 | 10 | +18.9% | -43.1% | +5.3% | -7.7% | -4.3% | 0.000 |
| cheap-g10-k10 | 85% | 3 | 10 | +22.9% | -41.2% | +8.7% | -4.6% | -4.0% | 0.000 |
| cheap-g10-k20 | 85% | 3 | 10 | +24.4% | -40.5% | +10.1% | -3.4% | -2.4% | 0.000 |

| Mode, k | vs combined @100 | vs combined @1,000 | vs combined @10,000 | vs best order @100 | vs best order @1,000 | vs best order @10,000 | Break-even vs best order | Break-even vs always-separate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| full-k10 | +22.5% | +4.0% | +2.2% | +8.4% | -8.0% | -9.6% | 186 rows | 19 rows |
| full-k20 | +42.6% | +4.8% | +1.1% | +26.2% | -7.2% | -10.6% | 339 rows | 39 rows |
| cheap-g3-k10 | +11.7% | +4.7% | +4.0% | -1.1% | -7.4% | -8.0% | 86 rows | 7 rows |
| cheap-g3-k20 | +20.1% | +8.0% | +6.8% | +6.3% | -4.4% | -5.5% | 211 rows | 13 rows |
| cheap-g5-k10 | +14.3% | +4.5% | +3.5% | +1.2% | -7.5% | -8.4% | 114 rows | 10 rows |
| cheap-g5-k20 | +18.6% | +5.4% | +4.0% | +5.0% | -6.7% | -7.9% | 162 rows | 14 rows |
| cheap-g10-k10 | +22.5% | +4.0% | +2.2% | +8.4% | -8.0% | -9.6% | 186 rows | 19 rows |
| cheap-g10-k20 | +24.1% | +4.2% | +2.2% | +9.9% | -7.8% | -9.6% | 201 rows | 21 rows |

## admiration AND optimism

Gold positives: 0

| Plan (all rows) | Total latency | Calls | F1 |
| --- | --- | --- | --- |
| `sequential:admiration,optimism` | 10 | 124 | 0.000 |
| `sequential:optimism,admiration` | 8 | 110 | 0.000 |
| `combined:admiration,optimism` | 8 | 100 | 0.000 |
| `independent:admiration,optimism` (always separate) | 16 | 200 | 0.000 |

| Mode, k | Picked oracle plan | Mean sampling cost | Mean total | vs always-combined | vs always-separate | vs best order | vs worst order | Prediction error | F1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| full-k10 | 70% | 2 | 10 | +20.8% | -37.9% | +18.6% | -3.6% | -5.3% | 0.000 |
| full-k20 | 75% | 5 | 12 | +40.3% | -27.9% | +37.7% | +11.9% | -6.4% | 0.000 |
| cheap-g3-k10 | 80% | 1 | 9 | +8.0% | -44.5% | +6.0% | -13.9% | -4.9% | 0.000 |
| cheap-g3-k20 | 60% | 2 | 9 | +13.8% | -41.5% | +11.7% | -9.2% | -9.1% | 0.000 |
| cheap-g5-k10 | 70% | 2 | 9 | +12.1% | -42.4% | +10.0% | -10.6% | -5.6% | 0.000 |
| cheap-g5-k20 | 60% | 2 | 10 | +17.0% | -39.9% | +14.8% | -6.7% | -6.9% | 0.000 |
| cheap-g10-k10 | 70% | 2 | 10 | +20.8% | -37.9% | +18.6% | -3.6% | -5.3% | 0.000 |
| cheap-g10-k20 | 60% | 3 | 10 | +24.6% | -36.0% | +22.4% | -0.6% | -6.4% | 0.000 |

| Mode, k | vs combined @100 | vs combined @1,000 | vs combined @10,000 | vs best order @100 | vs best order @1,000 | vs best order @10,000 | Break-even vs best order | Break-even vs always-separate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| full-k10 | +20.4% | +2.5% | +0.8% | +18.2% | +0.7% | -1.1% | 1,523 rows | 21 rows |
| full-k20 | +39.2% | +4.3% | +0.9% | +36.7% | +2.4% | -1.0% | 2,781 rows | 41 rows |
| cheap-g3-k10 | +7.6% | +1.1% | +0.4% | +5.6% | -0.8% | -1.4% | 483 rows | 8 rows |
| cheap-g3-k20 | +12.8% | +2.0% | +0.9% | +10.8% | +0.1% | -1.0% | 1,083 rows | 13 rows |
| cheap-g5-k10 | +11.6% | +1.7% | +0.7% | +9.6% | -0.2% | -1.2% | 850 rows | 12 rows |
| cheap-g5-k20 | +16.1% | +2.3% | +0.9% | +14.0% | +0.4% | -0.9% | 1,375 rows | 16 rows |
| cheap-g10-k10 | +20.4% | +2.5% | +0.8% | +18.2% | +0.7% | -1.1% | 1,523 rows | 21 rows |
| cheap-g10-k20 | +23.6% | +3.0% | +1.0% | +21.3% | +1.1% | -0.9% | 2,048 rows | 24 rows |

## gratitude AND optimism

Gold positives: 1

| Plan (all rows) | Total latency | Calls | F1 |
| --- | --- | --- | --- |
| `sequential:gratitude,optimism` | 9 | 109 | 0.667 |
| `sequential:optimism,gratitude` | 9 | 110 | 0.667 |
| `combined:gratitude,optimism` | 8 | 100 | 0.500 |
| `independent:gratitude,optimism` (always separate) | 16 | 200 | 0.667 |

| Mode, k | Picked oracle plan | Mean sampling cost | Mean total | vs always-combined | vs always-separate | vs best order | vs worst order | Prediction error | F1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| full-k10 | 60% | 2 | 10 | +22.2% | -37.0% | +19.4% | +10.0% | -7.9% | 0.567 |
| full-k20 | 55% | 5 | 12 | +41.0% | -27.3% | +37.7% | +27.0% | -5.1% | 0.592 |
| cheap-g3-k10 | 45% | 1 | 10 | +13.9% | -41.3% | +11.2% | +2.6% | -10.6% | 0.592 |
| cheap-g3-k20 | 30% | 2 | 10 | +22.4% | -36.9% | +19.6% | +10.3% | -11.5% | 0.617 |
| cheap-g5-k10 | 35% | 2 | 10 | +17.4% | -39.4% | +14.7% | +5.8% | -10.2% | 0.608 |
| cheap-g5-k20 | 45% | 3 | 10 | +21.0% | -37.6% | +18.2% | +9.0% | -5.9% | 0.592 |
| cheap-g10-k10 | 60% | 2 | 10 | +22.6% | -36.8% | +19.7% | +10.4% | -8.0% | 0.567 |
| cheap-g10-k20 | 35% | 3 | 11 | +28.6% | -33.7% | +25.7% | +15.9% | -4.9% | 0.608 |

| Mode, k | vs combined @100 | vs combined @1,000 | vs combined @10,000 | vs best order @100 | vs best order @1,000 | vs best order @10,000 | Break-even vs best order | Break-even vs always-separate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| full-k10 | +21.4% | +3.8% | +2.0% | +18.6% | +1.4% | -0.4% | 3,534 rows | 21 rows |
| full-k20 | +40.2% | +5.4% | +1.9% | +36.9% | +2.9% | -0.5% | 4,448 rows | 42 rows |
| cheap-g3-k10 | +13.2% | +4.4% | +3.6% | +10.5% | +2.0% | +1.2% | never rows | 11 rows |
| cheap-g3-k20 | +22.0% | +6.0% | +4.4% | +19.1% | +3.6% | +2.0% | never rows | 20 rows |
| cheap-g5-k10 | +16.7% | +5.0% | +3.8% | +14.0% | +2.6% | +1.4% | never rows | 14 rows |
| cheap-g5-k20 | +20.6% | +4.4% | +2.8% | +17.8% | +2.0% | +0.4% | never rows | 20 rows |
| cheap-g10-k10 | +21.8% | +4.2% | +2.4% | +19.0% | +1.8% | +0.1% | 16,130 rows | 21 rows |
| cheap-g10-k20 | +27.9% | +5.0% | +2.7% | +24.9% | +2.5% | +0.3% | never rows | 28 rows |

## gratitude AND admiration AND optimism

Gold positives: 0

| Plan (all rows) | Total latency | Calls | F1 |
| --- | --- | --- | --- |
| `sequential:gratitude,admiration,optimism` | 9 | 112 | 0.000 |
| `sequential:gratitude,optimism,admiration` | 9 | 111 | 0.000 |
| `sequential:admiration,gratitude,optimism` | 11 | 127 | 0.000 |
| `sequential:admiration,optimism,gratitude` | 11 | 129 | 0.000 |
| `sequential:optimism,gratitude,admiration` | 9 | 112 | 0.000 |
| `sequential:optimism,admiration,gratitude` | 9 | 115 | 0.000 |
| `combined:gratitude,admiration,optimism` | 9 | 100 | 0.000 |
| `independent:gratitude,admiration,optimism` (always separate) | 25 | 300 | 0.000 |

| Mode, k | Picked oracle plan | Mean sampling cost | Mean total | vs always-combined | vs always-separate | vs best order | vs worst order | Prediction error | F1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| full-k10 | 55% | 3 | 11 | +32.3% | -54.1% | +30.0% | +4.5% | -8.6% | 0.000 |
| full-k20 | 60% | 7 | 14 | +60.7% | -44.3% | +57.9% | +27.0% | -8.4% | 0.000 |
| cheap-g3-k10 | 55% | 2 | 10 | +15.8% | -59.9% | +13.7% | -8.5% | -11.1% | 0.000 |
| cheap-g3-k20 | 40% | 2 | 11 | +22.8% | -57.4% | +20.7% | -3.0% | -12.8% | 0.000 |
| cheap-g5-k10 | 45% | 2 | 10 | +21.5% | -57.9% | +19.4% | -4.0% | -11.2% | 0.000 |
| cheap-g5-k20 | 50% | 3 | 11 | +24.3% | -56.9% | +22.1% | -1.8% | -8.2% | 0.000 |
| cheap-g10-k10 | 55% | 3 | 11 | +32.3% | -54.1% | +30.0% | +4.5% | -8.6% | 0.000 |
| cheap-g10-k20 | 55% | 4 | 12 | +35.0% | -53.2% | +32.7% | +6.7% | -7.5% | 0.000 |

| Mode, k | vs combined @100 | vs combined @1,000 | vs combined @10,000 | vs best order @100 | vs best order @1,000 | vs best order @10,000 | Break-even vs best order | Break-even vs always-separate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| full-k10 | +31.5% | +5.6% | +3.0% | +29.2% | +3.7% | +1.2% | never rows | 15 rows |
| full-k20 | +59.3% | +7.8% | +2.7% | +56.5% | +5.9% | +0.9% | never rows | 31 rows |
| cheap-g3-k10 | +15.1% | +4.8% | +3.8% | +13.1% | +3.0% | +2.0% | never rows | 6 rows |
| cheap-g3-k20 | +21.9% | +5.9% | +4.3% | +19.7% | +4.0% | +2.4% | never rows | 10 rows |
| cheap-g5-k10 | +20.7% | +5.7% | +4.2% | +18.6% | +3.9% | +2.4% | never rows | 9 rows |
| cheap-g5-k20 | +23.4% | +4.2% | +2.3% | +21.3% | +2.4% | +0.5% | never rows | 11 rows |
| cheap-g10-k10 | +31.5% | +5.6% | +3.0% | +29.2% | +3.7% | +1.2% | never rows | 15 rows |
| cheap-g10-k20 | +34.0% | +4.7% | +1.7% | +31.7% | +2.9% | -0.0% | 9,071 rows | 17 rows |
