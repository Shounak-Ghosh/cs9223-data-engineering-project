# Replay benchmark: sembench-cars

Objective `latency`; 20 seeds; k in [10, 20]; cheap-mode guard rows [3, 5, 10] (`g`); agreement threshold 0.95. No API calls.

## crash AND injury

Gold positives: 129

| Plan (all rows) | Total latency | Calls | F1 |
| --- | --- | --- | --- |
| `sequential:crash,injury` | 84 | 881 | 0.824 |
| `sequential:injury,crash` | 72 | 712 | 0.824 |
| `combined:crash,injury` | 43 | 600 | 0.824 |
| `independent:crash,injury` (always separate) | 115 | 1,200 | 0.824 |

| Mode, k | Picked oracle plan | Mean sampling cost | Mean total | vs always-combined | vs always-separate | vs best order | vs worst order | Prediction error | F1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| full-k10 | 95% | 3 | 47 | +7.5% | -59.4% | -34.8% | -44.2% | -0.0% | 0.824 |
| full-k20 | 100% | 5 | 47 | +8.8% | -58.9% | -34.1% | -43.6% | +3.2% | 0.824 |
| cheap-g3-k10 | 85% | 1 | 48 | +11.2% | -58.0% | -32.6% | -42.3% | -5.0% | 0.824 |
| cheap-g3-k20 | 90% | 2 | 47 | +8.2% | -59.1% | -34.4% | -43.8% | -1.0% | 0.824 |
| cheap-g5-k10 | 85% | 2 | 49 | +11.9% | -57.7% | -32.2% | -41.9% | -4.6% | 0.824 |
| cheap-g5-k20 | 90% | 2 | 47 | +9.0% | -58.8% | -34.0% | -43.4% | -1.3% | 0.824 |
| cheap-g10-k10 | 95% | 3 | 47 | +7.5% | -59.4% | -34.8% | -44.2% | -0.0% | 0.824 |
| cheap-g10-k20 | 100% | 3 | 45 | +4.4% | -60.6% | -36.8% | -45.8% | +3.2% | 0.824 |

| Mode, k | vs combined @100 | vs combined @1,000 | vs combined @10,000 | vs best order @100 | vs best order @1,000 | vs best order @10,000 | Break-even vs best order | Break-even vs always-separate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| full-k10 | +28.7% | +5.8% | +3.5% | -22.0% | -35.9% | -37.3% | 41 rows | 16 rows |
| full-k20 | +53.1% | +5.3% | +0.5% | -7.2% | -36.2% | -39.1% | 82 rows | 32 rows |
| cheap-g3-k10 | +17.9% | +10.6% | +9.8% | -28.6% | -33.0% | -33.4% | 15 rows | 5 rows |
| cheap-g3-k20 | +16.8% | +7.5% | +6.6% | -29.2% | -34.8% | -35.4% | 18 rows | 7 rows |
| cheap-g5-k10 | +22.6% | +11.0% | +9.9% | -25.7% | -32.7% | -33.4% | 23 rows | 8 rows |
| cheap-g5-k20 | +21.2% | +8.0% | +6.6% | -26.5% | -34.6% | -35.4% | 25 rows | 9 rows |
| cheap-g10-k10 | +28.7% | +5.8% | +3.5% | -22.0% | -35.9% | -37.3% | 41 rows | 16 rows |
| cheap-g10-k20 | +26.7% | +2.7% | +0.3% | -23.2% | -37.8% | -39.2% | 41 rows | 16 rows |

## crash AND brakes

Gold positives: 39

| Plan (all rows) | Total latency | Calls | F1 |
| --- | --- | --- | --- |
| `sequential:crash,brakes` | 84 | 881 | 0.535 |
| `sequential:brakes,crash` | 64 | 678 | 0.535 |
| `combined:crash,brakes` | 48 | 600 | 0.535 |
| `independent:crash,brakes` (always separate) | 113 | 1,200 | 0.535 |

| Mode, k | Picked oracle plan | Mean sampling cost | Mean total | vs always-combined | vs always-separate | vs best order | vs worst order | Prediction error | F1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| full-k10 | 90% | 3 | 51 | +7.3% | -54.8% | -19.3% | -38.7% | -2.9% | 0.535 |
| full-k20 | 100% | 5 | 52 | +7.8% | -54.6% | -18.9% | -38.4% | -1.3% | 0.535 |
| cheap-g3-k10 | 85% | 1 | 51 | +6.3% | -55.2% | -20.0% | -39.3% | -5.1% | 0.535 |
| cheap-g3-k20 | 75% | 2 | 53 | +10.1% | -53.6% | -17.2% | -37.1% | -8.3% | 0.535 |
| cheap-g5-k10 | 75% | 2 | 53 | +10.4% | -53.5% | -17.0% | -37.0% | -7.5% | 0.535 |
| cheap-g5-k20 | 95% | 3 | 50 | +3.7% | -56.3% | -22.0% | -40.7% | -2.7% | 0.535 |
| cheap-g10-k10 | 90% | 3 | 51 | +7.3% | -54.8% | -19.3% | -38.7% | -2.5% | 0.535 |
| cheap-g10-k20 | 90% | 3 | 51 | +7.3% | -54.8% | -19.3% | -38.7% | -3.4% | 0.535 |

| Mode, k | vs combined @100 | vs combined @1,000 | vs combined @10,000 | vs best order @100 | vs best order @1,000 | vs best order @10,000 | Break-even vs best order | Break-even vs always-separate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| full-k10 | +26.9% | +5.7% | +3.5% | -4.6% | -20.5% | -22.1% | 80 rows | 18 rows |
| full-k20 | +46.5% | +4.7% | +0.5% | +10.2% | -21.3% | -24.4% | 141 rows | 34 rows |
| cheap-g3-k10 | +12.9% | +5.7% | +5.0% | -15.1% | -20.5% | -21.0% | 28 rows | 6 rows |
| cheap-g3-k20 | +19.0% | +9.3% | +8.3% | -10.5% | -17.8% | -18.5% | 44 rows | 8 rows |
| cheap-g5-k10 | +20.6% | +9.5% | +8.4% | -9.3% | -17.6% | -18.5% | 50 rows | 10 rows |
| cheap-g5-k20 | +14.1% | +2.9% | +1.8% | -14.2% | -22.6% | -23.4% | 40 rows | 9 rows |
| cheap-g10-k10 | +26.9% | +5.7% | +3.5% | -4.6% | -20.5% | -22.1% | 80 rows | 18 rows |
| cheap-g10-k20 | +27.2% | +5.7% | +3.5% | -4.3% | -20.5% | -22.1% | 81 rows | 18 rows |

## injury AND airbags

Gold positives: 71

| Plan (all rows) | Total latency | Calls | F1 |
| --- | --- | --- | --- |
| `sequential:injury,airbags` | 72 | 712 | 0.667 |
| `sequential:airbags,injury` | 68 | 670 | 0.667 |
| `combined:injury,airbags` | 48 | 600 | 0.679 |
| `independent:injury,airbags` (always separate) | 119 | 1,200 | 0.667 |

| Mode, k | Picked oracle plan | Mean sampling cost | Mean total | vs always-combined | vs always-separate | vs best order | vs worst order | Prediction error | F1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| full-k10 | 80% | 3 | 54 | +13.3% | -54.9% | -20.8% | -25.5% | -9.2% | 0.676 |
| full-k20 | 95% | 5 | 53 | +10.8% | -55.9% | -22.5% | -27.2% | -1.7% | 0.678 |
| cheap-g3-k10 | 70% | 1 | 55 | +16.3% | -53.7% | -18.7% | -23.6% | -15.7% | 0.675 |
| cheap-g3-k20 | 65% | 2 | 56 | +18.8% | -52.7% | -17.0% | -22.0% | -14.6% | 0.674 |
| cheap-g5-k10 | 70% | 2 | 55 | +16.4% | -53.6% | -18.6% | -23.5% | -14.2% | 0.675 |
| cheap-g5-k20 | 60% | 3 | 58 | +22.7% | -51.1% | -14.2% | -19.4% | -15.8% | 0.674 |
| cheap-g10-k10 | 80% | 3 | 54 | +13.3% | -54.9% | -20.8% | -25.5% | -9.2% | 0.676 |
| cheap-g10-k20 | 80% | 4 | 54 | +14.6% | -54.4% | -19.9% | -24.7% | -6.9% | 0.676 |

| Mode, k | vs combined @100 | vs combined @1,000 | vs combined @10,000 | vs best order @100 | vs best order @1,000 | vs best order @10,000 | Break-even vs best order | Break-even vs always-separate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| full-k10 | +31.2% | +11.7% | +9.7% | -8.3% | -21.9% | -23.3% | 65 rows | 15 rows |
| full-k20 | +51.2% | +7.5% | +3.1% | +5.7% | -24.9% | -27.9% | 120 rows | 33 rows |
| cheap-g3-k10 | +22.4% | +15.5% | +14.8% | -14.4% | -19.2% | -19.7% | 27 rows | 6 rows |
| cheap-g3-k20 | +28.4% | +17.6% | +16.6% | -10.2% | -17.8% | -18.5% | 45 rows | 9 rows |
| cheap-g5-k10 | +25.7% | +15.4% | +14.4% | -12.1% | -19.3% | -20.0% | 40 rows | 8 rows |
| cheap-g5-k20 | +35.9% | +21.1% | +19.7% | -5.0% | -15.3% | -16.3% | 69 rows | 12 rows |
| cheap-g10-k10 | +31.2% | +11.7% | +9.7% | -8.3% | -21.9% | -23.3% | 65 rows | 15 rows |
| cheap-g10-k20 | +35.9% | +12.6% | +10.2% | -5.0% | -21.3% | -22.9% | 79 rows | 18 rows |

## crash AND injury AND airbags

Gold positives: 71

| Plan (all rows) | Total latency | Calls | F1 |
| --- | --- | --- | --- |
| `sequential:crash,injury,airbags` | 97 | 990 | 0.667 |
| `sequential:crash,airbags,injury` | 93 | 945 | 0.667 |
| `sequential:injury,crash,airbags` | 85 | 821 | 0.667 |
| `sequential:injury,airbags,crash` | 77 | 752 | 0.667 |
| `sequential:airbags,crash,injury` | 75 | 734 | 0.667 |
| `sequential:airbags,injury,crash` | 73 | 710 | 0.667 |
| `combined:crash,injury,airbags` | 55 | 600 | 0.655 |
| `independent:crash,injury,airbags` (always separate) | 176 | 1,800 | 0.667 |

| Mode, k | Picked oracle plan | Mean sampling cost | Mean total | vs always-combined | vs always-separate | vs best order | vs worst order | Prediction error | F1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| full-k10 | 75% | 4 | 64 | +15.8% | -63.7% | -12.1% | -34.4% | -13.5% | 0.658 |
| full-k20 | 95% | 8 | 62 | +12.5% | -64.7% | -14.7% | -36.3% | -4.8% | 0.656 |
| cheap-g3-k10 | 55% | 2 | 66 | +18.8% | -62.7% | -9.9% | -32.7% | -22.9% | 0.660 |
| cheap-g3-k20 | 65% | 3 | 64 | +16.0% | -63.6% | -12.0% | -34.3% | -16.4% | 0.659 |
| cheap-g5-k10 | 60% | 2 | 66 | +19.2% | -62.6% | -9.6% | -32.4% | -21.2% | 0.659 |
| cheap-g5-k20 | 65% | 3 | 65 | +17.1% | -63.3% | -11.2% | -33.6% | -16.0% | 0.659 |
| cheap-g10-k10 | 75% | 4 | 64 | +15.4% | -63.8% | -12.4% | -34.6% | -13.5% | 0.658 |
| cheap-g10-k20 | 75% | 5 | 64 | +15.3% | -63.8% | -12.5% | -34.6% | -11.3% | 0.658 |

| Mode, k | vs combined @100 | vs combined @1,000 | vs combined @10,000 | vs best order @100 | vs best order @1,000 | vs best order @10,000 | Break-even vs best order | Break-even vs always-separate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| full-k10 | +39.4% | +13.7% | +11.1% | +5.8% | -13.8% | -15.7% | 136 rows | 14 rows |
| full-k20 | +63.9% | +8.2% | +2.6% | +24.3% | -17.9% | -22.2% | 208 rows | 29 rows |
| cheap-g3-k10 | +27.4% | +17.8% | +16.8% | -3.3% | -10.6% | -11.4% | 71 rows | 5 rows |
| cheap-g3-k20 | +27.9% | +14.8% | +13.5% | -3.0% | -12.9% | -13.9% | 79 rows | 7 rows |
| cheap-g5-k10 | +31.6% | +17.9% | +16.5% | -0.2% | -10.6% | -11.6% | 98 rows | 7 rows |
| cheap-g5-k20 | +32.7% | +15.4% | +13.7% | +0.7% | -12.4% | -13.7% | 105 rows | 9 rows |
| cheap-g10-k10 | +39.1% | +13.3% | +10.7% | +5.5% | -14.1% | -16.0% | 134 rows | 14 rows |
| cheap-g10-k20 | +42.6% | +12.9% | +9.9% | +8.2% | -14.4% | -16.6% | 148 rows | 16 rows |
