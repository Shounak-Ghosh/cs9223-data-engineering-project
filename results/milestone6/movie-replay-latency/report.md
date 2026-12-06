# Replay benchmark: sembench-movie

Objective `latency`; 20 seeds; k in [10, 20]; cheap-mode guard rows [3, 5, 10] (`g`); agreement threshold 0.95. No API calls.

## acting_quality AND positive

Gold positives: 14

| Plan (all rows) | Total latency | Calls | F1 |
| --- | --- | --- | --- |
| `sequential:acting_quality,positive` | 9 | 116 | 0.727 |
| `sequential:positive,acting_quality` | 13 | 164 | 0.727 |
| `combined:acting_quality,positive` | 8 | 100 | 0.727 |
| `independent:acting_quality,positive` (always separate) | 16 | 200 | 0.727 |

| Mode, k | Picked oracle plan | Mean sampling cost | Mean total | vs always-combined | vs always-separate | vs best order | vs worst order | Prediction error | F1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| full-k10 | 60% | 2 | 10 | +24.2% | -35.5% | +11.0% | -22.3% | -7.4% | 0.727 |
| full-k20 | 90% | 5 | 12 | +39.9% | -27.3% | +25.1% | -12.4% | -2.3% | 0.727 |
| cheap-g3-k10 | 65% | 1 | 9 | +12.7% | -41.5% | +0.8% | -29.5% | -7.3% | 0.727 |
| cheap-g3-k20 | 70% | 2 | 10 | +14.6% | -40.5% | +2.4% | -28.3% | -7.5% | 0.727 |
| cheap-g5-k10 | 75% | 2 | 10 | +14.2% | -40.7% | +2.1% | -28.5% | -4.6% | 0.727 |
| cheap-g5-k20 | 70% | 2 | 10 | +17.7% | -38.9% | +5.3% | -26.3% | -6.5% | 0.727 |
| cheap-g10-k10 | 60% | 2 | 10 | +24.2% | -35.5% | +11.0% | -22.3% | -7.8% | 0.727 |
| cheap-g10-k20 | 75% | 3 | 10 | +24.9% | -35.1% | +11.7% | -21.8% | -4.9% | 0.727 |

| Mode, k | vs combined @100 | vs combined @1,000 | vs combined @10,000 | vs best order @100 | vs best order @1,000 | vs best order @10,000 | Break-even vs best order | Break-even vs always-separate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| full-k10 | +23.4% | +6.6% | +4.9% | +10.3% | -4.7% | -6.2% | 263 rows | 21 rows |
| full-k20 | +39.5% | +5.0% | +1.6% | +24.8% | -6.1% | -9.2% | 360 rows | 42 rows |
| cheap-g3-k10 | +12.5% | +5.0% | +4.2% | +0.6% | -6.1% | -6.8% | 109 rows | 9 rows |
| cheap-g3-k20 | +14.0% | +4.6% | +3.7% | +2.0% | -6.5% | -7.3% | 127 rows | 12 rows |
| cheap-g5-k10 | +13.8% | +4.0% | +3.1% | +1.8% | -7.0% | -7.8% | 122 rows | 12 rows |
| cheap-g5-k20 | +17.2% | +4.9% | +3.7% | +4.8% | -6.2% | -7.3% | 165 rows | 15 rows |
| cheap-g10-k10 | +23.4% | +6.6% | +4.9% | +10.3% | -4.7% | -6.2% | 263 rows | 21 rows |
| cheap-g10-k20 | +24.2% | +5.1% | +3.2% | +11.1% | -6.0% | -7.7% | 239 rows | 24 rows |
