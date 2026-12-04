# Replay benchmark: sembench-medical

Objective `input_tokens`; 20 seeds; k in [10, 20]; cheap-mode guard rows [3, 5, 10] (`g`); agreement threshold 0.95. No API calls.

## skin AND fever

Gold positives: 45

| Plan (all rows) | Total input_tokens | Calls | F1 |
| --- | --- | --- | --- |
| `sequential:skin,fever` | 461,366 | 1,472 | 0.824 |
| `sequential:fever,skin` | 475,209 | 1,507 | 0.824 |
| `combined:skin,fever` | 396,107 | 1,200 | 0.819 |
| `independent:skin,fever` (always separate) | 753,814 | 2,400 | 0.824 |

| Mode, k | Picked oracle plan | Mean sampling cost | Mean total | vs always-combined | vs always-separate | vs best order | vs worst order | Prediction error | F1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| full-k10 | 75% | 9,598 | 418,695 | +5.7% | -44.5% | -9.2% | -11.9% | -2.9% | 0.820 |
| full-k20 | 100% | 19,180 | 408,680 | +3.2% | -45.8% | -11.4% | -14.0% | +0.1% | 0.820 |
| cheap-g3-k10 | 80% | 5,181 | 411,508 | +3.9% | -45.4% | -10.8% | -13.4% | -3.7% | 0.820 |
| cheap-g3-k20 | 100% | 8,494 | 397,994 | +0.5% | -47.2% | -13.7% | -16.2% | +0.1% | 0.819 |
| cheap-g5-k10 | 75% | 6,443 | 415,959 | +5.0% | -44.8% | -9.8% | -12.5% | -3.2% | 0.820 |
| cheap-g5-k20 | 100% | 9,752 | 399,253 | +0.8% | -47.0% | -13.5% | -16.0% | +0.1% | 0.819 |
| cheap-g10-k10 | 75% | 9,598 | 418,695 | +5.7% | -44.5% | -9.2% | -11.9% | -3.3% | 0.820 |
| cheap-g10-k20 | 95% | 12,898 | 405,785 | +2.4% | -46.2% | -12.0% | -14.6% | +0.4% | 0.819 |

| Mode, k | vs combined @100 | vs combined @1,000 | vs combined @10,000 | vs best order @100 | vs best order @1,000 | vs best order @10,000 | Break-even vs best order | Break-even vs always-separate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| full-k10 | +22.8% | +6.0% | +4.3% | +5.4% | -9.0% | -10.4% | 151 rows | 22 rows |
| full-k20 | +38.1% | +3.8% | +0.4% | +18.6% | -10.9% | -13.8% | 231 rows | 42 rows |
| cheap-g3-k10 | +10.0% | +4.0% | +3.4% | -5.6% | -10.7% | -11.3% | 51 rows | 8 rows |
| cheap-g3-k20 | +5.7% | +0.6% | +0.1% | -9.2% | -13.7% | -14.1% | 35 rows | 6 rows |
| cheap-g5-k10 | +14.5% | +5.2% | +4.2% | -1.7% | -9.7% | -10.5% | 84 rows | 12 rows |
| cheap-g5-k20 | +9.5% | +1.0% | +0.1% | -6.0% | -13.3% | -14.1% | 58 rows | 11 rows |
| cheap-g10-k10 | +22.8% | +6.0% | +4.3% | +5.4% | -9.0% | -10.4% | 151 rows | 22 rows |
| cheap-g10-k20 | +20.4% | +2.8% | +1.0% | +3.4% | -11.8% | -13.3% | 125 rows | 22 rows |

## infectious AND respiratory

Gold positives: 100

| Plan (all rows) | Total input_tokens | Calls | F1 |
| --- | --- | --- | --- |
| `sequential:infectious,respiratory` | 581,204 | 1,852 | 0.612 |
| `sequential:respiratory,infectious` | 453,955 | 1,446 | 0.612 |
| `combined:infectious,respiratory` | 393,707 | 1,200 | 0.606 |
| `independent:infectious,respiratory` (always separate) | 751,414 | 2,400 | 0.612 |

| Mode, k | Picked oracle plan | Mean sampling cost | Mean total | vs always-combined | vs always-separate | vs best order | vs worst order | Prediction error | F1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| full-k10 | 100% | 9,558 | 399,979 | +1.6% | -46.8% | -11.9% | -31.2% | +0.2% | 0.606 |
| full-k20 | 100% | 19,100 | 406,240 | +3.2% | -45.9% | -10.5% | -30.1% | +0.1% | 0.606 |
| cheap-g3-k10 | 100% | 5,155 | 395,576 | +0.5% | -47.4% | -12.9% | -31.9% | +0.2% | 0.606 |
| cheap-g3-k20 | 95% | 8,448 | 398,872 | +1.3% | -46.9% | -12.1% | -31.4% | -0.2% | 0.606 |
| cheap-g5-k10 | 100% | 6,413 | 396,834 | +0.8% | -47.2% | -12.6% | -31.7% | +0.2% | 0.606 |
| cheap-g5-k20 | 95% | 9,702 | 400,076 | +1.6% | -46.8% | -11.9% | -31.2% | -0.1% | 0.606 |
| cheap-g10-k10 | 100% | 9,558 | 399,979 | +1.6% | -46.8% | -11.9% | -31.2% | +0.2% | 0.606 |
| cheap-g10-k20 | 95% | 12,838 | 403,133 | +2.4% | -46.4% | -11.2% | -30.6% | -0.2% | 0.606 |

| Mode, k | vs combined @100 | vs combined @1,000 | vs combined @10,000 | vs best order @100 | vs best order @1,000 | vs best order @10,000 | Break-even vs best order | Break-even vs always-separate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| full-k10 | +19.1% | +1.9% | +0.2% | +3.3% | -11.6% | -13.1% | 125 rows | 21 rows |
| full-k20 | +38.2% | +3.8% | +0.4% | +19.9% | -10.0% | -12.9% | 250 rows | 42 rows |
| cheap-g3-k10 | +5.7% | +0.6% | +0.1% | -8.3% | -12.8% | -13.2% | 37 rows | 6 rows |
| cheap-g3-k20 | +7.3% | +1.4% | +0.8% | -6.9% | -12.0% | -12.6% | 45 rows | 7 rows |
| cheap-g5-k10 | +9.5% | +1.0% | +0.1% | -5.0% | -12.4% | -13.2% | 62 rows | 11 rows |
| cheap-g5-k20 | +11.0% | +1.8% | +0.9% | -3.8% | -11.7% | -12.5% | 70 rows | 11 rows |
| cheap-g10-k10 | +19.1% | +1.9% | +0.2% | +3.3% | -11.6% | -13.1% | 125 rows | 21 rows |
| cheap-g10-k20 | +20.3% | +2.7% | +1.0% | +4.3% | -10.9% | -12.4% | 134 rows | 22 rows |

## infectious AND fever AND skin

Gold positives: 45

| Plan (all rows) | Total input_tokens | Calls | F1 |
| --- | --- | --- | --- |
| `sequential:infectious,fever,skin` | 679,610 | 2,159 | 0.824 |
| `sequential:infectious,skin,fever` | 631,380 | 2,011 | 0.824 |
| `sequential:fever,infectious,skin` | 572,311 | 1,814 | 0.824 |
| `sequential:fever,skin,infectious` | 487,694 | 1,547 | 0.824 |
| `sequential:skin,infectious,fever` | 510,998 | 1,631 | 0.824 |
| `sequential:skin,fever,infectious` | 473,851 | 1,512 | 0.824 |
| `combined:infectious,fever,skin` | 414,107 | 1,200 | 0.795 |
| `independent:infectious,fever,skin` (always separate) | 1,129,521 | 3,600 | 0.824 |

| Mode, k | Picked oracle plan | Mean sampling cost | Mean total | vs always-combined | vs always-separate | vs best order | vs worst order | Prediction error | F1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| full-k10 | 55% | 12,885 | 452,267 | +9.2% | -60.0% | -4.6% | -33.5% | -5.6% | 0.808 |
| full-k20 | 100% | 25,747 | 432,947 | +4.5% | -61.7% | -8.6% | -36.3% | +0.1% | 0.796 |
| cheap-g3-k10 | 60% | 6,266 | 443,664 | +7.1% | -60.7% | -6.4% | -34.7% | -7.1% | 0.807 |
| cheap-g3-k20 | 100% | 9,735 | 416,935 | +0.7% | -63.1% | -12.0% | -38.7% | +0.1% | 0.795 |
| cheap-g5-k10 | 55% | 8,157 | 448,289 | +8.3% | -60.3% | -5.4% | -34.0% | -6.3% | 0.808 |
| cheap-g5-k20 | 100% | 11,620 | 418,820 | +1.1% | -62.9% | -11.6% | -38.4% | +0.1% | 0.795 |
| cheap-g10-k10 | 55% | 12,885 | 452,267 | +9.2% | -60.0% | -4.6% | -33.5% | -6.3% | 0.808 |
| cheap-g10-k20 | 95% | 16,334 | 426,629 | +3.0% | -62.2% | -10.0% | -37.2% | +0.5% | 0.797 |

| Mode, k | vs combined @100 | vs combined @1,000 | vs combined @10,000 | vs best order @100 | vs best order @1,000 | vs best order @10,000 | Break-even vs best order | Break-even vs always-separate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| full-k10 | +33.6% | +9.6% | +7.2% | +16.7% | -4.2% | -6.3% | 356 rows | 16 rows |
| full-k20 | +54.6% | +5.5% | +0.5% | +35.1% | -7.8% | -12.1% | 379 rows | 32 rows |
| cheap-g3-k10 | +16.4% | +7.2% | +6.3% | +1.8% | -6.3% | -7.1% | 125 rows | 6 rows |
| cheap-g3-k20 | +8.2% | +0.8% | +0.1% | -5.4% | -11.9% | -12.5% | 57 rows | 5 rows |
| cheap-g5-k10 | +22.1% | +8.5% | +7.1% | +6.7% | -5.2% | -6.4% | 202 rows | 9 rows |
| cheap-g5-k20 | +13.7% | +1.4% | +0.1% | -0.7% | -11.4% | -12.5% | 95 rows | 8 rows |
| cheap-g10-k10 | +33.6% | +9.6% | +7.2% | +16.7% | -4.2% | -6.3% | 356 rows | 16 rows |
| cheap-g10-k20 | +28.5% | +3.5% | +1.0% | +12.3% | -9.5% | -11.7% | 203 rows | 16 rows |

## skin_detailed AND fever

Gold positives: 45

| Plan (all rows) | Total input_tokens | Calls | F1 |
| --- | --- | --- | --- |
| `sequential:skin_detailed,fever` | 599,460 | 1,457 | 0.800 |
| `sequential:fever,skin_detailed` | 511,742 | 1,507 | 0.800 |
| `combined:skin_detailed,fever` | 538,907 | 1,200 | 0.800 |
| `independent:skin_detailed,fever` (always separate) | 896,614 | 2,400 | 0.800 |

| Mode, k | Picked oracle plan | Mean sampling cost | Mean total | vs always-combined | vs always-separate | vs best order | vs worst order | Prediction error | F1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| full-k10 | 60% | 11,978 | 539,436 | +0.1% | -39.8% | +5.4% | -10.0% | -4.4% | 0.800 |
| full-k20 | 75% | 23,940 | 534,081 | -0.9% | -40.4% | +4.4% | -10.9% | -3.1% | 0.800 |
| cheap-g3-k10 | 60% | 6,728 | 536,409 | -0.5% | -40.2% | +4.8% | -10.5% | -4.7% | 0.800 |
| cheap-g3-k20 | 70% | 11,231 | 527,532 | -2.1% | -41.2% | +3.1% | -12.0% | -3.3% | 0.800 |
| cheap-g5-k10 | 60% | 8,228 | 537,247 | -0.3% | -40.1% | +5.0% | -10.4% | -4.5% | 0.800 |
| cheap-g5-k20 | 70% | 12,727 | 528,499 | -1.9% | -41.1% | +3.3% | -11.8% | -3.3% | 0.800 |
| cheap-g10-k10 | 60% | 11,978 | 539,436 | +0.1% | -39.8% | +5.4% | -10.0% | -4.4% | 0.800 |
| cheap-g10-k20 | 75% | 16,468 | 529,672 | -1.7% | -40.9% | +3.5% | -11.6% | -3.1% | 0.800 |

| Mode, k | vs combined @100 | vs combined @1,000 | vs combined @10,000 | vs best order @100 | vs best order @1,000 | vs best order @10,000 | Break-even vs best order | Break-even vs always-separate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| full-k10 | +15.5% | +0.3% | -1.2% | +21.6% | +5.7% | +4.1% | never rows | 25 rows |
| full-k20 | +30.3% | -0.4% | -3.4% | +37.2% | +4.9% | +1.7% | never rows | 49 rows |
| cheap-g3-k10 | +8.7% | -0.3% | -1.2% | +14.5% | +5.0% | +4.0% | never rows | 15 rows |
| cheap-g3-k20 | +12.9% | -1.9% | -3.4% | +18.9% | +3.3% | +1.8% | never rows | 23 rows |
| cheap-g5-k10 | +10.6% | -0.1% | -1.2% | +16.5% | +5.2% | +4.0% | never rows | 18 rows |
| cheap-g5-k20 | +15.0% | -1.7% | -3.3% | +21.1% | +3.5% | +1.8% | never rows | 27 rows |
| cheap-g10-k10 | +15.5% | +0.3% | -1.2% | +21.6% | +5.7% | +4.1% | never rows | 25 rows |
| cheap-g10-k20 | +20.5% | -1.4% | -3.5% | +26.9% | +3.9% | +1.6% | never rows | 35 rows |
