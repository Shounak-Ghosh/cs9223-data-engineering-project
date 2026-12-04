# Cross-dataset summary

Baseline plans over all rows. Best and worst fixed orders are by input
tokens. Runtime is the sum of recorded per-call latencies (serial
execution); it drifts about ±15% between runs, while token counts are exact.

| Dataset | Query | Gold + | Strategy | Calls | Input tokens | USD | Runtime (s) | F1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sembench-movie | acting_quality AND positive | 14 | Always-combined ★ | 100 | 32,956 | $0.00138 | 8.3 | 0.727 |
| sembench-movie | acting_quality AND positive | 14 | Best fixed order | 116 | 36,362 | $0.00153 | 9.3 | 0.727 |
| sembench-movie | acting_quality AND positive | 14 | Worst fixed order | 164 | 50,889 | $0.00214 | 13.3 | 0.727 |
| sembench-movie | acting_quality AND positive | 14 | Always-separate | 200 | 62,212 | $0.00261 | 16.1 | 0.727 |
| goemotions | admiration AND optimism | 0 | Always-combined ★ | 100 | 30,997 | $0.00130 | 8.3 | 0.000 |
| goemotions | admiration AND optimism | 0 | Best fixed order | 110 | 32,196 | $0.00135 | 8.5 | 0.000 |
| goemotions | admiration AND optimism | 0 | Worst fixed order | 124 | 36,236 | $0.00152 | 10.4 | 0.000 |
| goemotions | admiration AND optimism | 0 | Always-separate | 200 | 58,494 | $0.00246 | 16.1 | 0.000 |
| goemotions | gratitude AND admiration | 0 | Always-combined ★ | 100 | 30,697 | $0.00129 | 8.2 | 0.000 |
| goemotions | gratitude AND admiration | 0 | Best fixed order | 109 | 31,630 | $0.00133 | 9.2 | 0.000 |
| goemotions | gratitude AND admiration | 0 | Worst fixed order | 124 | 36,164 | $0.00152 | 10.5 | 0.000 |
| goemotions | gratitude AND admiration | 0 | Always-separate | 200 | 58,194 | $0.00244 | 17.0 | 0.000 |
| goemotions | gratitude AND admiration AND optimism | 0 | Always-combined | 100 | 32,497 | $0.00136 | 8.6 | 0.000 |
| goemotions | gratitude AND admiration AND optimism | 0 | Best fixed order ★ | 111 | 32,221 | $0.00135 | 9.4 | 0.000 |
| goemotions | gratitude AND admiration AND optimism | 0 | Worst fixed order | 129 | 37,661 | $0.00158 | 10.8 | 0.000 |
| goemotions | gratitude AND admiration AND optimism | 0 | Always-separate | 300 | 87,491 | $0.00367 | 24.7 | 0.000 |
| goemotions | gratitude AND optimism | 1 | Always-combined ★ | 100 | 30,797 | $0.00129 | 8.4 | 0.500 |
| goemotions | gratitude AND optimism | 1 | Best fixed order | 109 | 31,639 | $0.00133 | 9.3 | 0.667 |
| goemotions | gratitude AND optimism | 1 | Worst fixed order | 110 | 32,176 | $0.00135 | 8.6 | 0.667 |
| goemotions | gratitude AND optimism | 1 | Always-separate | 200 | 58,294 | $0.00245 | 16.2 | 0.667 |
| sembench-medical | infectious AND fever AND skin | 45 | Always-combined ★ | 1,200 | 414,107 | $0.01739 | 76.9 | 0.795 |
| sembench-medical | infectious AND fever AND skin | 45 | Best fixed order | 1,512 | 473,851 | $0.01990 | 152.1 | 0.824 |
| sembench-medical | infectious AND fever AND skin | 45 | Worst fixed order | 2,159 | 679,610 | $0.02854 | 213.7 | 0.824 |
| sembench-medical | infectious AND fever AND skin | 45 | Always-separate | 3,600 | 1,129,521 | $0.04744 | 363.0 | 0.824 |
| sembench-medical | infectious AND respiratory | 100 | Always-combined ★ | 1,200 | 393,707 | $0.01654 | 111.2 | 0.606 |
| sembench-medical | infectious AND respiratory | 100 | Best fixed order | 1,446 | 453,955 | $0.01907 | 145.7 | 0.612 |
| sembench-medical | infectious AND respiratory | 100 | Worst fixed order | 1,852 | 581,204 | $0.02441 | 187.7 | 0.612 |
| sembench-medical | infectious AND respiratory | 100 | Always-separate | 2,400 | 751,414 | $0.03156 | 243.2 | 0.612 |
| sembench-medical | skin AND fever | 45 | Always-combined ★ | 1,200 | 396,107 | $0.01664 | 106.2 | 0.819 |
| sembench-medical | skin AND fever | 45 | Best fixed order | 1,472 | 461,366 | $0.01938 | 148.0 | 0.824 |
| sembench-medical | skin AND fever | 45 | Worst fixed order | 1,507 | 475,209 | $0.01996 | 150.2 | 0.824 |
| sembench-medical | skin AND fever | 45 | Always-separate | 2,400 | 753,814 | $0.03166 | 241.4 | 0.824 |
| sembench-medical | skin_detailed AND fever | 45 | Always-combined | 1,200 | 538,907 | $0.02263 | 77.5 | 0.800 |
| sembench-medical | skin_detailed AND fever | 45 | Best fixed order ★ | 1,507 | 511,742 | $0.02149 | 157.0 | 0.800 |
| sembench-medical | skin_detailed AND fever | 45 | Worst fixed order | 1,457 | 599,460 | $0.02518 | 151.7 | 0.800 |
| sembench-medical | skin_detailed AND fever | 45 | Always-separate | 2,400 | 896,614 | $0.03766 | 246.9 | 0.800 |
| sembench-cars | crash AND brakes | 39 | Always-combined ★ | 600 | 298,681 | $0.01254 | 47.8 | 0.535 |
| sembench-cars | crash AND brakes | 39 | Best fixed order | 678 | 324,945 | $0.01365 | 63.5 | 0.535 |
| sembench-cars | crash AND brakes | 39 | Worst fixed order | 881 | 426,450 | $0.01791 | 83.6 | 0.535 |
| sembench-cars | crash AND brakes | 39 | Always-separate | 1,200 | 572,162 | $0.02403 | 113.4 | 0.535 |
| sembench-cars | crash AND injury | 129 | Always-combined ★ | 600 | 295,681 | $0.01242 | 43.4 | 0.824 |
| sembench-cars | crash AND injury | 129 | Best fixed order | 712 | 340,068 | $0.01428 | 71.6 | 0.824 |
| sembench-cars | crash AND injury | 129 | Worst fixed order | 881 | 425,045 | $0.01785 | 83.6 | 0.824 |
| sembench-cars | crash AND injury | 129 | Always-separate | 1,200 | 569,162 | $0.02390 | 114.8 | 0.824 |
| sembench-cars | crash AND injury AND airbags | 71 | Always-combined ★ | 600 | 305,881 | $0.01285 | 55.1 | 0.655 |
| sembench-cars | crash AND injury AND airbags | 71 | Best fixed order | 710 | 336,262 | $0.01412 | 72.7 | 0.667 |
| sembench-cars | crash AND injury AND airbags | 71 | Worst fixed order | 990 | 479,639 | $0.02014 | 97.3 | 0.667 |
| sembench-cars | crash AND injury AND airbags | 71 | Always-separate | 1,800 | 852,843 | $0.03582 | 175.8 | 0.667 |
| sembench-cars | injury AND airbags | 71 | Always-combined ★ | 600 | 293,881 | $0.01234 | 47.5 | 0.679 |
| sembench-cars | injury AND airbags | 71 | Best fixed order | 670 | 316,940 | $0.01331 | 68.0 | 0.667 |
| sembench-cars | injury AND airbags | 71 | Worst fixed order | 712 | 339,732 | $0.01427 | 72.3 | 0.667 |
| sembench-cars | injury AND airbags | 71 | Always-separate | 1,200 | 567,362 | $0.02383 | 119.3 | 0.667 |

★ = cheapest plan by input tokens (the oracle).

## Optimizer (cheap-g5-k20), mean over seeds

| Dataset | Query | Objective | Picked oracle | vs always-combined | vs best order | vs worst order | vs always-separate | Prediction error | Mean calls | F1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sembench-movie | acting_quality AND positive | input_tokens | 95% | +10.8% | +0.4% | -28.3% | -41.3% | -0.3% | 112 | 0.727 |
| sembench-movie | acting_quality AND positive | latency | 70% | +17.7% | +5.3% | -26.3% | -38.9% | -6.5% | 119 | 0.727 |
| goemotions | admiration AND optimism | input_tokens | 60% | +17.0% | +12.6% | +0.1% | -38.0% | -2.6% | 120 | 0.000 |
| goemotions | gratitude AND admiration | input_tokens | 45% | +19.3% | +15.8% | +1.3% | -37.0% | -3.3% | 123 | 0.000 |
| goemotions | gratitude AND admiration AND optimism | input_tokens | 10% | +27.7% | +28.8% | +10.2% | -52.6% | -7.4% | 139 | 0.000 |
| goemotions | gratitude AND optimism | input_tokens | 35% | +21.2% | +18.0% | +16.0% | -36.0% | -4.3% | 126 | 0.608 |
| goemotions | admiration AND optimism | latency | 60% | +17.0% | +14.8% | -6.7% | -39.9% | -6.9% | 120 | 0.000 |
| goemotions | gratitude AND admiration | latency | 70% | +18.9% | +5.3% | -7.7% | -43.1% | -4.3% | 117 | 0.000 |
| goemotions | gratitude AND admiration AND optimism | latency | 50% | +24.3% | +22.1% | -1.8% | -56.9% | -8.2% | 128 | 0.000 |
| goemotions | gratitude AND optimism | latency | 45% | +21.0% | +18.2% | +9.0% | -37.6% | -5.9% | 123 | 0.592 |
| sembench-medical | infectious AND fever AND skin | input_tokens | 100% | +1.1% | -11.6% | -38.4% | -62.9% | +0.1% | 1,215 | 0.795 |
| sembench-medical | infectious AND respiratory | input_tokens | 95% | +1.6% | -11.9% | -31.2% | -46.8% | -0.1% | 1,223 | 0.606 |
| sembench-medical | skin AND fever | input_tokens | 100% | +0.8% | -13.5% | -16.0% | -47.0% | +0.1% | 1,210 | 0.819 |
| sembench-medical | skin_detailed AND fever | input_tokens | 70% | -1.9% | +3.3% | -11.8% | -41.1% | -3.3% | 1,435 | 0.800 |
| sembench-medical | infectious AND fever AND skin | latency | 100% | +1.9% | -48.5% | -63.3% | -78.4% | -0.9% | 1,215 | 0.795 |
| sembench-medical | infectious AND respiratory | latency | 65% | +12.3% | -14.2% | -33.4% | -48.6% | -9.5% | 1,301 | 0.608 |
| sembench-medical | skin AND fever | latency | 75% | +11.4% | -20.0% | -21.2% | -51.0% | -11.7% | 1,287 | 0.820 |
| sembench-medical | skin_detailed AND fever | latency | 100% | +1.3% | -48.2% | -50.0% | -68.2% | +2.4% | 1,210 | 0.800 |
| sembench-cars | crash AND brakes | input_tokens | 75% | +4.4% | -4.0% | -26.9% | -45.5% | -3.2% | 633 | 0.535 |
| sembench-cars | crash AND injury | input_tokens | 90% | +3.4% | -10.1% | -28.1% | -46.3% | -2.3% | 623 | 0.824 |
| sembench-cars | crash AND injury AND airbags | input_tokens | 70% | +7.0% | -2.7% | -31.8% | -61.6% | -5.2% | 658 | 0.658 |
| sembench-cars | injury AND airbags | input_tokens | 70% | +5.1% | -2.5% | -9.1% | -45.5% | -4.0% | 638 | 0.675 |
| sembench-cars | crash AND brakes | latency | 95% | +3.7% | -22.0% | -40.7% | -56.3% | -2.7% | 615 | 0.535 |
| sembench-cars | crash AND injury | latency | 90% | +9.0% | -34.0% | -43.4% | -58.8% | -1.3% | 623 | 0.824 |
| sembench-cars | crash AND injury AND airbags | latency | 65% | +17.1% | -11.2% | -33.6% | -63.3% | -16.0% | 672 | 0.659 |
| sembench-cars | injury AND airbags | latency | 60% | +22.7% | -14.2% | -19.4% | -51.1% | -15.8% | 654 | 0.674 |
