# Replay benchmark: sembench-cars-40

Objective `input_tokens`; 20 seeds; k in [10, 20]; cheap-mode guard rows [5] (`g`); agreement threshold 0.95. No API calls.

## crash AND injury

Gold positives: 8

| Plan (all rows) | Total input_tokens | Calls | F1 |
| --- | --- | --- | --- |
| `sequential:crash,injury` | 28,368 | 60 | 0.800 |
| `sequential:injury,crash` | 22,649 | 48 | 0.800 |
| `combined:crash,injury` | 19,251 | 40 | 0.800 |
| `independent:crash,injury` (always separate) | 37,022 | 80 | 0.800 |

| Mode, k | Picked oracle plan | Mean sampling cost | Mean total | vs always-combined | vs always-separate | vs best order | vs worst order | Prediction error | F1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| full-k10 | 85% | 13,764 | 28,844 | +49.8% | -22.1% | +27.3% | +1.7% | -6.1% | 0.800 |
| full-k20 | 100% | 27,820 | 37,551 | +95.1% | +1.4% | +65.8% | +32.4% | -1.9% | 0.800 |
| cheap-g5-k10 | 80% | 9,293 | 25,031 | +30.0% | -32.4% | +10.5% | -11.8% | -7.7% | 0.800 |
| cheap-g5-k20 | 85% | 14,182 | 25,515 | +32.5% | -31.1% | +12.7% | -10.1% | -4.9% | 0.800 |

| Mode, k | vs combined @100 | vs combined @1,000 | vs combined @10,000 | vs best order @100 | vs best order @1,000 | vs best order @10,000 | Break-even vs best order | Break-even vs always-separate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| full-k10 | +21.0% | +4.5% | +2.8% | +2.8% | -11.2% | -12.6% | 122 rows | 20 rows |
| full-k20 | +37.8% | +3.8% | +0.4% | +17.1% | -11.8% | -14.7% | 214 rows | 41 rows |
| cheap-g5-k10 | +13.5% | +4.5% | +3.6% | -3.5% | -11.2% | -11.9% | 71 rows | 11 rows |
| cheap-g5-k20 | +14.2% | +3.8% | +2.8% | -2.9% | -11.8% | -12.7% | 77 rows | 13 rows |

## crash AND brakes

Gold positives: 3

| Plan (all rows) | Total input_tokens | Calls | F1 |
| --- | --- | --- | --- |
| `sequential:crash,brakes` | 28,468 | 60 | 0.500 |
| `sequential:brakes,crash` | 21,167 | 46 | 0.500 |
| `combined:crash,brakes` | 19,451 | 40 | 0.500 |
| `independent:crash,brakes` (always separate) | 37,222 | 80 | 0.500 |

| Mode, k | Picked oracle plan | Mean sampling cost | Mean total | vs always-combined | vs always-separate | vs best order | vs worst order | Prediction error | F1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| full-k10 | 90% | 13,864 | 28,745 | +47.8% | -22.8% | +35.8% | +1.0% | -4.1% | 0.500 |
| full-k20 | 95% | 28,020 | 37,956 | +95.1% | +2.0% | +79.3% | +33.3% | -3.1% | 0.500 |
| cheap-g5-k10 | 90% | 9,368 | 24,463 | +25.8% | -34.3% | +15.6% | -14.1% | -3.8% | 0.500 |
| cheap-g5-k20 | 90% | 14,307 | 25,117 | +29.1% | -32.5% | +18.7% | -11.8% | -4.9% | 0.500 |

| Mode, k | vs combined @100 | vs combined @1,000 | vs combined @10,000 | vs best order @100 | vs best order @1,000 | vs best order @10,000 | Break-even vs best order | Break-even vs always-separate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| full-k10 | +19.3% | +2.7% | +1.1% | +9.6% | -5.6% | -7.1% | 232 rows | 20 rows |
| full-k20 | +38.0% | +4.2% | +0.8% | +26.8% | -4.3% | -7.4% | 448 rows | 41 rows |
| cheap-g5-k10 | +10.5% | +1.8% | +1.0% | +1.5% | -6.4% | -7.2% | 121 rows | 11 rows |
| cheap-g5-k20 | +11.8% | +2.0% | +1.0% | +2.7% | -6.3% | -7.2% | 137 rows | 12 rows |

## injury AND airbags

Gold positives: 4

| Plan (all rows) | Total input_tokens | Calls | F1 |
| --- | --- | --- | --- |
| `sequential:injury,airbags` | 22,625 | 48 | 0.667 |
| `sequential:airbags,injury` | 20,204 | 44 | 0.667 |
| `combined:injury,airbags` | 19,131 | 40 | 0.667 |
| `independent:injury,airbags` (always separate) | 36,902 | 80 | 0.667 |

| Mode, k | Picked oracle plan | Mean sampling cost | Mean total | vs always-combined | vs always-separate | vs best order | vs worst order | Prediction error | F1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| full-k10 | 60% | 13,704 | 29,014 | +51.7% | -21.4% | +43.6% | +28.2% | -8.9% | 0.667 |
| full-k20 | 95% | 27,700 | 37,441 | +95.7% | +1.5% | +85.3% | +65.5% | -2.6% | 0.667 |
| cheap-g5-k10 | 70% | 9,248 | 25,126 | +31.3% | -31.9% | +24.4% | +11.1% | -8.4% | 0.667 |
| cheap-g5-k20 | 70% | 14,107 | 26,237 | +37.1% | -28.9% | +29.9% | +16.0% | -5.4% | 0.667 |

| Mode, k | vs combined @100 | vs combined @1,000 | vs combined @10,000 | vs best order @100 | vs best order @1,000 | vs best order @10,000 | Break-even vs best order | Break-even vs always-separate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| full-k10 | +22.4% | +6.0% | +4.3% | +15.9% | +0.3% | -1.2% | 1,243 rows | 21 rows |
| full-k20 | +38.1% | +4.1% | +0.7% | +30.8% | -1.5% | -4.7% | 711 rows | 41 rows |
| cheap-g5-k10 | +14.0% | +4.6% | +3.7% | +8.0% | -0.9% | -1.8% | 514 rows | 12 rows |
| cheap-g5-k20 | +15.5% | +3.1% | +1.8% | +9.4% | -2.4% | -3.6% | 352 rows | 15 rows |

## crash AND injury AND airbags

Gold positives: 4

| Plan (all rows) | Total input_tokens | Calls | F1 |
| --- | --- | --- | --- |
| `sequential:crash,injury,airbags` | 32,094 | 67 | 0.667 |
| `sequential:crash,airbags,injury` | 30,121 | 64 | 0.667 |
| `sequential:injury,crash,airbags` | 26,375 | 55 | 0.667 |
| `sequential:injury,airbags,crash` | 23,531 | 50 | 0.667 |
| `sequential:airbags,crash,injury` | 21,969 | 48 | 0.667 |
| `sequential:airbags,injury,crash` | 21,110 | 46 | 0.667 |
| `combined:crash,injury,airbags` | 19,931 | 40 | 0.667 |
| `independent:crash,injury,airbags` (always separate) | 55,473 | 120 | 0.667 |

| Mode, k | Picked oracle plan | Mean sampling cost | Mean total | vs always-combined | vs always-separate | vs best order | vs worst order | Prediction error | F1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| full-k10 | 60% | 18,446 | 34,693 | +74.1% | -37.5% | +64.3% | +8.1% | -11.6% | 0.667 |
| full-k20 | 80% | 37,279 | 47,824 | +139.9% | -13.8% | +126.5% | +49.0% | -5.9% | 0.667 |
| cheap-g5-k10 | 55% | 11,747 | 29,036 | +45.7% | -47.7% | +37.5% | -9.5% | -11.8% | 0.667 |
| cheap-g5-k20 | 65% | 16,845 | 30,120 | +51.1% | -45.7% | +42.7% | -6.2% | -8.3% | 0.667 |

| Mode, k | vs combined @100 | vs combined @1,000 | vs combined @10,000 | vs best order @100 | vs best order @1,000 | vs best order @10,000 | Break-even vs best order | Break-even vs always-separate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| full-k10 | +31.8% | +7.9% | +5.5% | +24.4% | +1.9% | -0.4% | 4,077 rows | 15 rows |
| full-k20 | +56.4% | +7.4% | +2.6% | +47.7% | +1.4% | -3.2% | 1,392 rows | 31 rows |
| cheap-g5-k10 | +20.5% | +6.9% | +5.5% | +13.8% | +0.9% | -0.4% | 2,663 rows | 9 rows |
| cheap-g5-k20 | +21.4% | +4.7% | +3.1% | +14.6% | -1.1% | -2.7% | 613 rows | 11 rows |
