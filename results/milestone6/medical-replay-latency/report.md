# Replay benchmark: sembench-medical

Objective `latency`; 20 seeds; k in [10, 20]; cheap-mode guard rows [3, 5, 10] (`g`); agreement threshold 0.95. No API calls.

## skin AND fever

Gold positives: 45

| Plan (all rows) | Total latency | Calls | F1 |
| --- | --- | --- | --- |
| `sequential:skin,fever` | 148 | 1,472 | 0.824 |
| `sequential:fever,skin` | 150 | 1,507 | 0.824 |
| `combined:skin,fever` | 106 | 1,200 | 0.819 |
| `independent:skin,fever` (always separate) | 241 | 2,400 | 0.824 |

| Mode, k | Picked oracle plan | Mean sampling cost | Mean total | vs always-combined | vs always-separate | vs best order | vs worst order | Prediction error | F1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| full-k10 | 85% | 3 | 115 | +7.8% | -52.6% | -22.6% | -23.7% | -9.5% | 0.820 |
| full-k20 | 95% | 6 | 112 | +5.7% | -53.5% | -24.1% | -25.2% | -4.6% | 0.820 |
| cheap-g3-k10 | 75% | 1 | 118 | +10.8% | -51.2% | -20.4% | -21.6% | -15.2% | 0.820 |
| cheap-g3-k20 | 65% | 2 | 122 | +15.1% | -49.3% | -17.3% | -18.6% | -16.3% | 0.821 |
| cheap-g5-k10 | 75% | 2 | 118 | +11.1% | -51.1% | -20.2% | -21.4% | -12.9% | 0.820 |
| cheap-g5-k20 | 75% | 3 | 118 | +11.4% | -51.0% | -20.0% | -21.2% | -11.7% | 0.820 |
| cheap-g10-k10 | 85% | 3 | 115 | +7.8% | -52.6% | -22.6% | -23.7% | -9.9% | 0.820 |
| cheap-g10-k20 | 85% | 4 | 115 | +7.9% | -52.5% | -22.5% | -23.6% | -7.3% | 0.820 |

| Mode, k | vs combined @100 | vs combined @1,000 | vs combined @10,000 | vs best order @100 | vs best order @1,000 | vs best order @10,000 | Break-even vs best order | Break-even vs always-separate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| full-k10 | +27.9% | +8.1% | +6.1% | -8.2% | -22.4% | -23.8% | 66 rows | 18 rows |
| full-k20 | +46.2% | +6.4% | +2.4% | +5.0% | -23.6% | -26.5% | 118 rows | 35 rows |
| cheap-g3-k10 | +18.2% | +10.9% | +10.1% | -15.1% | -20.4% | -20.9% | 28 rows | 7 rows |
| cheap-g3-k20 | +25.3% | +15.2% | +14.2% | -10.0% | -17.3% | -18.0% | 45 rows | 10 rows |
| cheap-g5-k10 | +22.2% | +11.2% | +10.2% | -12.3% | -20.1% | -20.9% | 41 rows | 10 rows |
| cheap-g5-k20 | +23.5% | +11.5% | +10.3% | -11.3% | -20.0% | -20.8% | 46 rows | 11 rows |
| cheap-g10-k10 | +27.9% | +8.1% | +6.1% | -8.2% | -22.4% | -23.8% | 66 rows | 18 rows |
| cheap-g10-k20 | +27.7% | +8.2% | +6.2% | -8.4% | -22.3% | -23.7% | 65 rows | 18 rows |

## infectious AND respiratory

Gold positives: 100

| Plan (all rows) | Total latency | Calls | F1 |
| --- | --- | --- | --- |
| `sequential:infectious,respiratory` | 188 | 1,852 | 0.612 |
| `sequential:respiratory,infectious` | 146 | 1,446 | 0.612 |
| `combined:infectious,respiratory` | 111 | 1,200 | 0.606 |
| `independent:infectious,respiratory` (always separate) | 243 | 2,400 | 0.612 |

| Mode, k | Picked oracle plan | Mean sampling cost | Mean total | vs always-combined | vs always-separate | vs best order | vs worst order | Prediction error | F1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| full-k10 | 75% | 3 | 122 | +9.6% | -49.8% | -16.3% | -35.0% | -6.2% | 0.607 |
| full-k20 | 70% | 6 | 126 | +13.0% | -48.3% | -13.7% | -33.0% | -5.7% | 0.608 |
| cheap-g3-k10 | 45% | 2 | 131 | +17.9% | -46.1% | -9.9% | -30.1% | -18.4% | 0.609 |
| cheap-g3-k20 | 60% | 3 | 126 | +13.5% | -48.1% | -13.3% | -32.7% | -10.7% | 0.608 |
| cheap-g5-k10 | 65% | 2 | 125 | +12.0% | -48.8% | -14.5% | -33.6% | -10.7% | 0.608 |
| cheap-g5-k20 | 65% | 3 | 125 | +12.3% | -48.6% | -14.2% | -33.4% | -9.5% | 0.608 |
| cheap-g10-k10 | 75% | 3 | 122 | +9.6% | -49.8% | -16.3% | -35.0% | -6.2% | 0.607 |
| cheap-g10-k20 | 75% | 4 | 122 | +9.9% | -49.7% | -16.1% | -34.9% | -4.4% | 0.607 |

| Mode, k | vs combined @100 | vs combined @1,000 | vs combined @10,000 | vs best order @100 | vs best order @1,000 | vs best order @10,000 | Break-even vs best order | Break-even vs always-separate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| full-k10 | +30.2% | +10.0% | +8.0% | -0.6% | -16.0% | -17.5% | 97 rows | 20 rows |
| full-k20 | +52.7% | +13.6% | +9.7% | +16.6% | -13.2% | -16.2% | 200 rows | 40 rows |
| cheap-g3-k10 | +28.6% | +18.2% | +17.1% | -1.8% | -9.7% | -10.5% | 83 rows | 11 rows |
| cheap-g3-k20 | +26.5% | +13.8% | +12.5% | -3.4% | -13.1% | -14.1% | 76 rows | 13 rows |
| cheap-g5-k10 | +24.5% | +12.2% | +11.0% | -4.9% | -14.3% | -15.3% | 68 rows | 13 rows |
| cheap-g5-k20 | +28.4% | +12.6% | +11.0% | -1.9% | -14.0% | -15.2% | 87 rows | 16 rows |
| cheap-g10-k10 | +30.2% | +10.0% | +8.0% | -0.6% | -16.0% | -17.5% | 97 rows | 20 rows |
| cheap-g10-k20 | +33.1% | +10.3% | +8.0% | +1.7% | -15.8% | -17.5% | 109 rows | 23 rows |

## infectious AND fever AND skin

Gold positives: 45

| Plan (all rows) | Total latency | Calls | F1 |
| --- | --- | --- | --- |
| `sequential:infectious,fever,skin` | 214 | 2,159 | 0.824 |
| `sequential:infectious,skin,fever` | 200 | 2,011 | 0.824 |
| `sequential:fever,infectious,skin` | 179 | 1,814 | 0.824 |
| `sequential:fever,skin,infectious` | 154 | 1,547 | 0.824 |
| `sequential:skin,infectious,fever` | 164 | 1,631 | 0.824 |
| `sequential:skin,fever,infectious` | 152 | 1,512 | 0.824 |
| `combined:infectious,fever,skin` | 77 | 1,200 | 0.795 |
| `independent:infectious,fever,skin` (always separate) | 363 | 3,600 | 0.824 |

| Mode, k | Picked oracle plan | Mean sampling cost | Mean total | vs always-combined | vs always-separate | vs best order | vs worst order | Prediction error | F1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| full-k10 | 95% | 4 | 84 | +8.8% | -76.9% | -45.0% | -60.8% | -1.0% | 0.797 |
| full-k20 | 100% | 7 | 83 | +7.9% | -77.1% | -45.5% | -61.2% | -0.9% | 0.796 |
| cheap-g3-k10 | 100% | 2 | 78 | +1.2% | -78.5% | -48.8% | -63.6% | -2.1% | 0.795 |
| cheap-g3-k20 | 100% | 2 | 78 | +1.1% | -78.6% | -48.9% | -63.6% | -0.9% | 0.795 |
| cheap-g5-k10 | 95% | 2 | 82 | +6.9% | -77.3% | -45.9% | -61.5% | -1.5% | 0.797 |
| cheap-g5-k20 | 100% | 3 | 78 | +1.9% | -78.4% | -48.5% | -63.3% | -0.9% | 0.795 |
| cheap-g10-k10 | 95% | 4 | 84 | +8.8% | -76.9% | -45.0% | -60.8% | -1.8% | 0.797 |
| cheap-g10-k20 | 95% | 4 | 84 | +8.8% | -76.9% | -45.0% | -60.8% | -2.3% | 0.797 |

| Mode, k | vs combined @100 | vs combined @1,000 | vs combined @10,000 | vs best order @100 | vs best order @1,000 | vs best order @10,000 | Break-even vs best order | Break-even vs always-separate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| full-k10 | +52.2% | +9.6% | +5.4% | -23.1% | -44.6% | -46.7% | 51 rows | 13 rows |
| full-k20 | +94.2% | +9.4% | +0.9% | -1.8% | -44.7% | -49.0% | 96 rows | 25 rows |
| cheap-g3-k10 | +14.3% | +1.4% | +0.1% | -42.2% | -48.7% | -49.4% | 15 rows | 4 rows |
| cheap-g3-k20 | +13.1% | +1.3% | +0.1% | -42.8% | -48.8% | -49.4% | 13 rows | 4 rows |
| cheap-g5-k10 | +29.2% | +7.3% | +5.1% | -34.7% | -45.7% | -46.8% | 26 rows | 7 rows |
| cheap-g5-k20 | +22.2% | +2.2% | +0.2% | -38.2% | -48.3% | -49.3% | 23 rows | 6 rows |
| cheap-g10-k10 | +52.2% | +9.6% | +5.4% | -23.1% | -44.6% | -46.7% | 51 rows | 13 rows |
| cheap-g10-k20 | +50.0% | +9.5% | +5.5% | -24.1% | -44.6% | -46.7% | 49 rows | 12 rows |

## skin_detailed AND fever

Gold positives: 45

| Plan (all rows) | Total latency | Calls | F1 |
| --- | --- | --- | --- |
| `sequential:skin_detailed,fever` | 152 | 1,457 | 0.800 |
| `sequential:fever,skin_detailed` | 157 | 1,507 | 0.800 |
| `combined:skin_detailed,fever` | 78 | 1,200 | 0.800 |
| `independent:skin_detailed,fever` (always separate) | 247 | 2,400 | 0.800 |

| Mode, k | Picked oracle plan | Mean sampling cost | Mean total | vs always-combined | vs always-separate | vs best order | vs worst order | Prediction error | F1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| full-k10 | 95% | 3 | 84 | +7.9% | -66.1% | -44.9% | -46.7% | -2.0% | 0.800 |
| full-k20 | 100% | 5 | 82 | +5.2% | -67.0% | -46.2% | -48.0% | +2.4% | 0.800 |
| cheap-g3-k10 | 95% | 1 | 82 | +5.7% | -66.8% | -46.0% | -47.8% | -1.1% | 0.800 |
| cheap-g3-k20 | 95% | 2 | 82 | +5.6% | -66.8% | -46.0% | -47.8% | -1.0% | 0.800 |
| cheap-g5-k10 | 95% | 2 | 82 | +6.3% | -66.6% | -45.7% | -47.5% | -0.9% | 0.800 |
| cheap-g5-k20 | 100% | 2 | 79 | +1.3% | -68.2% | -48.2% | -50.0% | +2.4% | 0.800 |
| cheap-g10-k10 | 95% | 3 | 84 | +7.9% | -66.1% | -44.9% | -46.7% | -2.0% | 0.800 |
| cheap-g10-k20 | 100% | 3 | 80 | +2.6% | -67.8% | -47.6% | -49.3% | +2.4% | 0.800 |

| Mode, k | vs combined @100 | vs combined @1,000 | vs combined @10,000 | vs best order @100 | vs best order @1,000 | vs best order @10,000 | Break-even vs best order | Break-even vs always-separate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| full-k10 | +37.7% | +8.4% | +5.5% | -29.6% | -44.6% | -46.1% | 36 rows | 15 rows |
| full-k20 | +63.3% | +6.3% | +0.6% | -16.6% | -45.7% | -48.6% | 66 rows | 29 rows |
| cheap-g3-k10 | +16.1% | +5.9% | +4.9% | -40.7% | -45.9% | -46.4% | 12 rows | 5 rows |
| cheap-g3-k20 | +14.9% | +5.8% | +4.9% | -41.3% | -45.9% | -46.4% | 11 rows | 5 rows |
| cheap-g5-k10 | +22.3% | +6.5% | +5.0% | -37.5% | -45.6% | -46.4% | 19 rows | 8 rows |
| cheap-g5-k20 | +16.0% | +1.6% | +0.2% | -40.7% | -48.1% | -48.8% | 17 rows | 7 rows |
| cheap-g10-k10 | +37.7% | +8.4% | +5.5% | -29.6% | -44.6% | -46.1% | 36 rows | 15 rows |
| cheap-g10-k20 | +32.1% | +3.2% | +0.3% | -32.5% | -47.3% | -48.7% | 34 rows | 15 rows |
