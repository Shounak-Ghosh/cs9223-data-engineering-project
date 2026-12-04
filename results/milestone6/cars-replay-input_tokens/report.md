# Replay benchmark: sembench-cars

Objective `input_tokens`; 20 seeds; k in [10, 20]; cheap-mode guard rows [3, 5, 10] (`g`); agreement threshold 0.95. No API calls.

## crash AND injury

Gold positives: 129

| Plan (all rows) | Total input_tokens | Calls | F1 |
| --- | --- | --- | --- |
| `sequential:crash,injury` | 425,045 | 881 | 0.824 |
| `sequential:injury,crash` | 340,068 | 712 | 0.824 |
| `combined:crash,injury` | 295,681 | 600 | 0.824 |
| `independent:crash,injury` (always separate) | 569,162 | 1,200 | 0.824 |

| Mode, k | Picked oracle plan | Mean sampling cost | Mean total | vs always-combined | vs always-separate | vs best order | vs worst order | Prediction error | F1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| full-k10 | 85% | 14,635 | 312,002 | +5.5% | -45.2% | -8.3% | -26.6% | -1.0% | 0.824 |
| full-k20 | 95% | 28,831 | 316,894 | +7.2% | -44.3% | -6.8% | -25.4% | -0.8% | 0.824 |
| cheap-g3-k10 | 80% | 7,863 | 308,202 | +4.2% | -45.8% | -9.4% | -27.5% | -2.4% | 0.824 |
| cheap-g3-k20 | 80% | 12,732 | 309,138 | +4.6% | -45.7% | -9.1% | -27.3% | -4.3% | 0.824 |
| cheap-g5-k10 | 75% | 9,748 | 312,155 | +5.6% | -45.2% | -8.2% | -26.6% | -3.0% | 0.824 |
| cheap-g5-k20 | 90% | 14,600 | 305,663 | +3.4% | -46.3% | -10.1% | -28.1% | -2.3% | 0.824 |
| cheap-g10-k10 | 85% | 14,635 | 312,002 | +5.5% | -45.2% | -8.3% | -26.6% | -1.0% | 0.824 |
| cheap-g10-k20 | 80% | 19,358 | 315,096 | +6.6% | -44.6% | -7.3% | -25.9% | -3.2% | 0.824 |

| Mode, k | vs combined @100 | vs combined @1,000 | vs combined @10,000 | vs best order @100 | vs best order @1,000 | vs best order @10,000 | Break-even vs best order | Break-even vs always-separate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| full-k10 | +21.7% | +4.2% | +2.4% | +5.8% | -9.4% | -10.9% | 153 rows | 22 rows |
| full-k20 | +39.1% | +4.6% | +1.1% | +20.9% | -9.1% | -12.1% | 269 rows | 42 rows |
| cheap-g3-k10 | +10.4% | +3.7% | +3.1% | -4.0% | -9.8% | -10.4% | 62 rows | 8 rows |
| cheap-g3-k20 | +11.8% | +3.9% | +3.1% | -2.8% | -9.7% | -10.4% | 73 rows | 10 rows |
| cheap-g5-k10 | +14.5% | +4.8% | +3.9% | -0.5% | -8.9% | -9.7% | 95 rows | 12 rows |
| cheap-g5-k20 | +12.6% | +2.6% | +1.6% | -2.1% | -10.8% | -11.7% | 82 rows | 12 rows |
| cheap-g10-k10 | +21.7% | +4.2% | +2.4% | +5.8% | -9.4% | -10.9% | 153 rows | 22 rows |
| cheap-g10-k20 | +23.8% | +5.1% | +3.2% | +7.7% | -8.6% | -10.3% | 174 rows | 23 rows |

## crash AND brakes

Gold positives: 39

| Plan (all rows) | Total input_tokens | Calls | F1 |
| --- | --- | --- | --- |
| `sequential:crash,brakes` | 426,450 | 881 | 0.535 |
| `sequential:brakes,crash` | 324,945 | 678 | 0.535 |
| `combined:crash,brakes` | 298,681 | 600 | 0.535 |
| `independent:crash,brakes` (always separate) | 572,162 | 1,200 | 0.535 |

| Mode, k | Picked oracle plan | Mean sampling cost | Mean total | vs always-combined | vs always-separate | vs best order | vs worst order | Prediction error | F1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| full-k10 | 55% | 14,735 | 320,246 | +7.2% | -44.0% | -1.4% | -24.9% | -3.6% | 0.535 |
| full-k20 | 95% | 29,031 | 319,088 | +6.8% | -44.2% | -1.8% | -25.2% | -0.6% | 0.535 |
| cheap-g3-k10 | 70% | 7,928 | 310,678 | +4.0% | -45.7% | -4.4% | -27.1% | -5.5% | 0.535 |
| cheap-g3-k20 | 80% | 12,847 | 308,639 | +3.3% | -46.1% | -5.0% | -27.6% | -3.2% | 0.535 |
| cheap-g5-k10 | 65% | 9,823 | 313,658 | +5.0% | -45.2% | -3.5% | -26.4% | -3.9% | 0.535 |
| cheap-g5-k20 | 75% | 14,725 | 311,895 | +4.4% | -45.5% | -4.0% | -26.9% | -3.2% | 0.535 |
| cheap-g10-k10 | 55% | 14,735 | 320,246 | +7.2% | -44.0% | -1.4% | -24.9% | -3.2% | 0.535 |
| cheap-g10-k20 | 80% | 19,508 | 314,459 | +5.3% | -45.0% | -3.2% | -26.3% | -1.6% | 0.535 |

| Mode, k | vs combined @100 | vs combined @1,000 | vs combined @10,000 | vs best order @100 | vs best order @1,000 | vs best order @10,000 | Break-even vs best order | Break-even vs always-separate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| full-k10 | +23.2% | +5.9% | +4.1% | +13.2% | -2.7% | -4.3% | 397 rows | 22 rows |
| full-k20 | +38.7% | +4.3% | +0.8% | +27.5% | -4.2% | -7.3% | 458 rows | 42 rows |
| cheap-g3-k10 | +10.7% | +3.4% | +2.7% | +1.8% | -4.9% | -5.6% | 131 rows | 9 rows |
| cheap-g3-k20 | +10.9% | +2.7% | +1.9% | +1.9% | -5.6% | -6.4% | 130 rows | 10 rows |
| cheap-g5-k10 | +14.5% | +4.2% | +3.2% | +5.2% | -4.2% | -5.1% | 200 rows | 13 rows |
| cheap-g5-k20 | +15.4% | +3.5% | +2.3% | +6.0% | -4.9% | -5.9% | 200 rows | 15 rows |
| cheap-g10-k10 | +23.2% | +5.9% | +4.1% | +13.2% | -2.7% | -4.3% | 397 rows | 22 rows |
| cheap-g10-k20 | +22.7% | +3.9% | +2.0% | +12.8% | -4.5% | -6.3% | 298 rows | 23 rows |

## injury AND airbags

Gold positives: 71

| Plan (all rows) | Total input_tokens | Calls | F1 |
| --- | --- | --- | --- |
| `sequential:injury,airbags` | 339,732 | 712 | 0.667 |
| `sequential:airbags,injury` | 316,940 | 670 | 0.667 |
| `combined:injury,airbags` | 293,881 | 600 | 0.679 |
| `independent:injury,airbags` (always separate) | 567,362 | 1,200 | 0.667 |

| Mode, k | Picked oracle plan | Mean sampling cost | Mean total | vs always-combined | vs always-separate | vs best order | vs worst order | Prediction error | F1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| full-k10 | 70% | 14,575 | 313,872 | +6.8% | -44.7% | -1.0% | -7.6% | -2.6% | 0.675 |
| full-k20 | 85% | 28,711 | 317,444 | +8.0% | -44.0% | +0.2% | -6.6% | -1.9% | 0.677 |
| cheap-g3-k10 | 70% | 7,824 | 307,102 | +4.5% | -45.9% | -3.1% | -9.6% | -4.0% | 0.675 |
| cheap-g3-k20 | 60% | 12,663 | 312,705 | +6.4% | -44.9% | -1.3% | -8.0% | -5.9% | 0.674 |
| cheap-g5-k10 | 65% | 9,703 | 311,070 | +5.8% | -45.2% | -1.9% | -8.4% | -3.6% | 0.674 |
| cheap-g5-k20 | 70% | 14,525 | 308,930 | +5.1% | -45.5% | -2.5% | -9.1% | -4.0% | 0.675 |
| cheap-g10-k10 | 70% | 14,575 | 313,872 | +6.8% | -44.7% | -1.0% | -7.6% | -2.6% | 0.675 |
| cheap-g10-k20 | 85% | 19,268 | 308,711 | +5.0% | -45.6% | -2.6% | -9.1% | -2.0% | 0.677 |

| Mode, k | vs combined @100 | vs combined @1,000 | vs combined @10,000 | vs best order @100 | vs best order @1,000 | vs best order @10,000 | Break-even vs best order | Break-even vs always-separate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| full-k10 | +22.9% | +5.5% | +3.7% | +14.0% | -2.2% | -3.8% | 448 rows | 22 rows |
| full-k20 | +39.9% | +5.4% | +1.9% | +29.7% | -2.3% | -5.5% | 610 rows | 42 rows |
| cheap-g3-k10 | +11.4% | +4.0% | +3.2% | +3.3% | -3.6% | -4.3% | 175 rows | 9 rows |
| cheap-g3-k20 | +16.5% | +5.5% | +4.4% | +8.0% | -2.2% | -3.2% | 344 rows | 14 rows |
| cheap-g5-k10 | +15.4% | +5.1% | +4.0% | +7.0% | -2.6% | -3.5% | 293 rows | 13 rows |
| cheap-g5-k20 | +16.9% | +4.2% | +2.9% | +8.4% | -3.4% | -4.6% | 277 rows | 16 rows |
| cheap-g10-k10 | +22.9% | +5.5% | +3.7% | +14.0% | -2.2% | -3.8% | 448 rows | 22 rows |
| cheap-g10-k20 | +22.3% | +3.6% | +1.8% | +13.4% | -3.9% | -5.6% | 330 rows | 23 rows |

## crash AND injury AND airbags

Gold positives: 71

| Plan (all rows) | Total input_tokens | Calls | F1 |
| --- | --- | --- | --- |
| `sequential:crash,injury,airbags` | 479,639 | 990 | 0.667 |
| `sequential:crash,airbags,injury` | 455,319 | 945 | 0.667 |
| `sequential:injury,crash,airbags` | 394,662 | 821 | 0.667 |
| `sequential:injury,airbags,crash` | 359,054 | 752 | 0.667 |
| `sequential:airbags,crash,injury` | 347,424 | 734 | 0.667 |
| `sequential:airbags,injury,crash` | 336,262 | 710 | 0.667 |
| `combined:crash,injury,airbags` | 305,881 | 600 | 0.655 |
| `independent:crash,injury,airbags` (always separate) | 852,843 | 1,800 | 0.667 |

| Mode, k | Picked oracle plan | Mean sampling cost | Mean total | vs always-combined | vs always-separate | vs best order | vs worst order | Prediction error | F1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| full-k10 | 65% | 19,607 | 336,106 | +9.9% | -60.6% | -0.0% | -29.9% | -4.1% | 0.659 |
| full-k20 | 85% | 38,628 | 341,236 | +11.6% | -60.0% | +1.5% | -28.9% | -2.9% | 0.657 |
| cheap-g3-k10 | 60% | 9,459 | 327,762 | +7.2% | -61.6% | -2.5% | -31.7% | -5.7% | 0.659 |
| cheap-g3-k20 | 65% | 14,505 | 327,859 | +7.2% | -61.6% | -2.5% | -31.6% | -6.6% | 0.659 |
| cheap-g5-k10 | 55% | 12,283 | 333,542 | +9.0% | -60.9% | -0.8% | -30.5% | -6.3% | 0.660 |
| cheap-g5-k20 | 70% | 17,304 | 327,341 | +7.0% | -61.6% | -2.7% | -31.8% | -5.2% | 0.658 |
| cheap-g10-k10 | 65% | 19,607 | 336,106 | +9.9% | -60.6% | -0.0% | -29.9% | -4.9% | 0.659 |
| cheap-g10-k20 | 75% | 24,433 | 332,458 | +8.7% | -61.0% | -1.1% | -30.7% | -4.2% | 0.658 |

| Mode, k | vs combined @100 | vs combined @1,000 | vs combined @10,000 | vs best order @100 | vs best order @1,000 | vs best order @10,000 | Break-even vs best order | Break-even vs always-separate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| full-k10 | +33.1% | +7.9% | +5.4% | +21.1% | -1.8% | -4.1% | 583 rows | 16 rows |
| full-k20 | +57.6% | +7.8% | +2.8% | +43.3% | -2.0% | -6.5% | 718 rows | 31 rows |
| cheap-g3-k10 | +16.5% | +6.4% | +5.4% | +6.0% | -3.2% | -4.1% | 240 rows | 6 rows |
| cheap-g3-k20 | +18.7% | +6.2% | +4.9% | +7.9% | -3.4% | -4.6% | 269 rows | 8 rows |
| cheap-g5-k10 | +22.1% | +7.9% | +6.5% | +11.1% | -1.8% | -3.1% | 438 rows | 9 rows |
| cheap-g5-k20 | +22.1% | +5.7% | +4.1% | +11.1% | -3.8% | -5.3% | 303 rows | 10 rows |
| cheap-g10-k10 | +33.1% | +7.9% | +5.4% | +21.1% | -1.8% | -4.1% | 583 rows | 16 rows |
| cheap-g10-k20 | +33.4% | +6.6% | +3.9% | +21.4% | -3.1% | -5.5% | 471 rows | 17 rows |
