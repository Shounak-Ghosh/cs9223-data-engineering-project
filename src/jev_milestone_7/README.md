# Milestone 7: analysis and failure cases

Implements the proposal's 11/26 milestone: "Analyze when the optimizer selects
the correct execution strategy, where its sample-based estimates fail, and
whether combining conditions affects semantic-answer quality. If time permits,
test adaptive re-optimization during execution."

This milestone adds:

1. **`jev-failure-analysis`**: one offline command that answers the three
   questions (Q1–Q3) for all 13 queries across the four datasets (Movie,
   GoEmotions, Medical, Cars), under both objectives (input tokens and
   runtime).
2. **A tie tolerance:** a refinement of the optimizer's plan choice suggested
   by the Milestone 5 hand-off. It is available on `jev-optimize` and
   `jev-benchmark` and evaluated on every query.

**API calls: zero.** Everything replays calls recorded in Milestones 2–6.
Adaptive re-optimization was not done; see [Future work](#future-work).

## 1. Run it

```bash
uv sync --locked
uv run pytest -q

uv run jev-failure-analysis --reports \
  results/milestone6/movie-replay-input_tokens results/milestone6/movie-replay-latency \
  results/milestone6/goemotions-replay-input_tokens results/milestone6/goemotions-replay-latency \
  results/milestone6/medical-replay-input_tokens results/milestone6/medical-replay-latency \
  results/milestone6/cars-replay-input_tokens results/milestone6/cars-replay-latency \
  --output-dir results/milestone7/failure-analysis

# Optional plots (matplotlib is not a project dependency)
uv run --with matplotlib python -m jev_milestone_7.plot results/milestone7/failure-analysis
```

It takes about 3 seconds.
- **Inputs:** the command rebuilds each replay from its `manifest.json` (same
  input, calls, pricing, threshold and queries) and re-simulates the seeds.
- **Settings:** `--settings` chooses the optimizer settings to re-simulate,
  default `cheap-g5-k20 full-k20`. The first one is also used for the
  tie-tolerance sweep. `--tolerances` defaults to `0 0.02 0.05 0.10`.
- **No API access:** the command never imports the SDK or reads credentials.

### Outputs (`results/milestone7/failure-analysis/`)

| File | Contents |
|---|---|
| `analysis.md` | All tables below, generated |
| `q1_plan_gap.csv`, `q1_gap_buckets.csv` | Per query × objective × setting: true gap between the two best plans, pick rate, mean and maximum regret |
| `q2_seeds.csv` | Per seed: chosen and oracle plans, regret, chosen- and oracle-plan prediction errors, selectivity error, zero-pass, cost-estimate error, quality-guard result, failure, causes |
| `q2_summary.csv`, `q2_conditions.csv` | Per-query aggregates; failure rate with and without each condition |
| `q3_combining.csv`, `q3_flips_by_group.csv` | Combined vs. separate answers per query and filter; flips by diagnosis or component |
| `tie_tolerance.csv` | The tie-tolerance sweep per query and objective |
| `q1_gap.png`, `tie_tolerance.png` | Plots |
| `manifest.json` | Input hashes, settings, thresholds, output hashes; `api_calls_made: 0` |

**Definitions:**
- **Oracle:** the cheapest candidate plan (any fixed order, or combined) on
  all rows, by the objective being analyzed.
- **Regret:** the chosen plan's true cost divided by the oracle's, minus 1.
- **A seed "fails"** if it picks a non-oracle plan or its cost prediction is
  off by more than 10%.

## 2. Q1: when does the optimizer pick the correct plan?

**It depends on how far apart the best two plans really are, and under the
token objective that is almost all it depends on.**

![Pick rate and regret vs. true gap](../../results/milestone7/failure-analysis/q1_gap.png)

The table covers every replayed setting (full/cheap mode, k ∈ {10, 20},
g ∈ {3, 5, 10}, 20 seeds each):

| Objective | True gap between best two plans | Cells | Picked oracle | Mean regret | Worst regret |
|---|---|---|---|---|---|
| Tokens | < 2% | 8 | 7% | +1.7% | +4.3% |
| | 2–5% | 24 | 56% | +1.5% | +4.5% |
| | 5–10% | 32 | 69% | +3.2% | +17.4% |
| | ≥ 10% | 40 | 88% | +1.8% | +23.4% |
| Runtime | < 2% | 16 | 60% | +1.7% | +10.6% |
| | 2–5% | 8 | 46% | +2.7% | +11.0% |
| | ≥ 10% | 80 | 82% | +6.3% | **+102.5%** |

- **Under tokens, wrong picks are mostly harmless.** When the plans are within
  5% of each other, the optimizer picks the oracle only 7–56% of the time.
  But a wrong pick then costs at most 4.5%, because the alternatives really
  are about as good. As the gap grows, the pick rate climbs to 88%.
- **The costly token failures** (worst regret +17% to +23%) happen at larger
  gaps, and they come from samples that badly underestimate a filter's pass
  rate (see Q2). The +23.4% worst case is Medical `infectious AND fever AND
  skin` with k = 10.
- **Under runtime, a large gap is no protection.** The optimizer sometimes
  picks a plan twice as slow, for example +102.5% on Medical
  `skin_detailed AND fever`. All of the worst runtime cases use cheap mode,
  where per-question latency is estimated from only the guard rows (g = 3, 5
  or 10). Latency is noisy enough that a few slow calls make a sequential
  plan look faster than it is.

## 3. Q2: where do the sample-based estimates fail?

### The estimates themselves are unbiased; the choice is not

For each seed we measured the prediction error of the plan the optimizer
**chose**, and of the **oracle plan**, which is fixed in advance and so is
not affected by the choice:

| Objective | Oracle-plan error (range over queries) | Chosen-plan error (range over queries) |
|---|---|---|
| Tokens (cheap k20 g5 and full k20) | −1.2% to +0.2% | −7.4% to +0.1% |

The estimator is essentially unbiased. The negative errors come from
**selection**: among several noisy estimates, the optimizer picks the one that
happens to look cheapest, so the chosen plan's estimate is low on average.
This is the **optimizer's curse**. It is largest where many plans are close,
such as the GoEmotions three-filter query, with seven candidates within 1%:
−7.4%. It is near 0 where one plan clearly wins, such as Medical `skin AND
fever`: +0.1%.

### What predicts a failure

Each condition was measured on every seed, failing or not. The table compares
the failure rate when the condition holds with the rate when it doesn't (cheap
k20 g5 and full k20, 520 seed-runs per objective):

| Objective | Condition | Seeds with it | Failure rate with | Failure rate without |
|---|---|---|---|---|
| Tokens | **Zero-pass sample** (a filter has no sampled passes but a nonzero true rate) | 40 | **88%** | 26% |
| | **Near-tie** (true gap < 5%) | 160 | **63%** | 16% |
| | Large selectivity error (> 0.10 absolute) | 229 | 31% | 31% |
| | Cost-estimate error > 10% | 14 | 57% | 30% |
| | Quality guard rejected combined | 2 | 100% | 31% |
| Runtime | **Cost-estimate error > 10%** | 222 | **54%** | 22% |
| | Near-tie | 120 | 52% | 31% |
| | Zero-pass sample | 40 | 48% | 35% |
| | Large selectivity error | 229 | 35% | 36% |

- **Zero-pass and near-zero samples** are the most dangerous token failure.
  The worst cases are Cars seeds 1, 15 and 16, where `injury` (true Jev pass
  rate 0.19) was sampled at 0.05, 0 and 0.10:
  - every plan starting with `injury` was predicted 15–23% too cheap;
  - the optimizer picked such a plan, costing **15–17% more than combining**
    on `crash AND injury`, `injury AND airbags` and the three-filter query.

  This is Milestone 3's zero-pass problem showing up in the optimizer.
- **Near-ties** cause most failures, but cheap ones (see Q1).
- **A large selectivity error alone predicts nothing** (31% vs. 31%). With
  k = 20, errors above 0.10 are common in seeds that succeed. What matters is
  the *direction*: a filter that looks much rarer than it is gets moved to the
  front.
- **Under runtime, the main driver is noisy cost estimates.** Full mode
  estimates each question's latency from all 20 sample rows, and picked the
  oracle far more often than cheap mode, which uses only 5. Examples: Movie
  90% vs. 70%; Medical `skin AND fever` 95% vs. 75%; Cars `injury AND
  airbags` 95% vs. 60%.
- **The quality guard caused 2 wrong picks.** In both, one borderline
  disagreement among the 5 guard rows blocked the combined plan, which was the
  oracle:
  - GoEmotions `gratitude AND optimism`, seed 9: +2.7% by tokens, +11% by
    runtime;
  - Medical `infectious AND respiratory`, seed 0: +15% by tokens, +31% by
    runtime.

  See Q3 for why such disagreements are almost always noise.

## 4. Q3: does combining conditions change Jev's answers?

**Rarely, never significantly, and only where Jev was undecided.** The table
compares the combined call with separate one-question calls on the same rows:

| Dataset | Query | AND answer flips | Combined says yes more / less | McNemar p | F1 combined / separate |
|---|---|---|---|---|---|
| Movie | `acting_quality AND positive` | 0 / 100 | – | 1.000 | 0.727 / 0.727 |
| GoEmotions | 4 queries | 1 / 400 in total | 1 / 0 | 1.000 | n/a (0–1 gold positives) |
| Medical | `skin AND fever` | 2 / 1,200 | 0 / 2 | 0.500 | 0.819 / 0.824 |
| | `infectious AND respiratory` | 3 / 1,200 | 3 / 0 | 0.250 | 0.606 / 0.612 |
| | `infectious AND fever AND skin` | 2 / 1,200 | 0 / 2 | 0.500 | 0.795 / 0.824 |
| | `skin_detailed AND fever` | 0 / 1,200 | – | 1.000 | 0.800 / 0.800 |
| Cars | `crash AND injury` | 0 / 600 | – | 1.000 | 0.824 / 0.824 |
| | `crash AND brakes` | 2 / 600 | 1 / 1 | 1.000 | 0.535 / 0.535 |
| | `injury AND airbags` | 1 / 600 | 1 / 0 | 1.000 | 0.679 / 0.667 |
| | `crash AND injury AND airbags` | 1 / 600 | 0 / 1 | 1.000 | 0.655 / 0.667 |

- **No systematic effect.** No query or filter shows a significant direction
  (smallest p = 0.125, for Medical `skin`). The mean probability shift between
  combined and separate is below 0.003 for every filter. F1 differences go
  both ways and are at most 0.03.
- **Flips happen only where Jev was undecided.** Combining flipped 42
  single-filter decisions across all queries. On every one, the separate
  call's probability was within 0.07 of the 0.5 threshold, with a median of
  0.01. For comparison, only about 4% of all decisions are that close to the
  threshold. Asking the questions together does not change what Jev
  understands; it moves rows that were already coin-flips.
- **Fuzzy predicates flip most often:** `infectious` (11–12 flips per query) and
  `skin` (3–4). Their flips are spread across many diagnoses rather than
  concentrated in one, with chicken pox (2–4 per query) the most common. Their
  gold labels are also the most debatable (see Milestone 6).
- **Flip count does not grow with prompt length or number of questions.** The
  long-prompt `skin_detailed` query had 0 AND flips, and the three-filter
  queries had no more flips per filter than the pairs.

### The 5-row quality guard cannot detect flips this rare

The guard compares combined and separate AND answers on g sampled rows and
blocks combining if they disagree too often. At the observed flip rates
(0.17–0.33% of rows on Medical and Cars):
- a 5-row guard sees a disagreement only 0.8–1.7% of the time;
- reaching 95% detection would take 900–1,800 rows.

So at g = 5 the guard essentially never detects real quality loss of this
size. When it does fire, it is reacting to one borderline row, and that is
exactly what produced the 2 wrong picks in Q2. The guard is still useful
against a *large* quality change, but its rule (block on a single
disagreement) is too sensitive for Jev's actual behavior.

## 5. Refinement: tie tolerance

**The rule:** combine unless a sequential plan is predicted to be more than t
cheaper. With tolerance t, the optimizer chooses the combined plan whenever
the quality guard allows it and its predicted cost is within (1 + t) × the
cheapest prediction. This aims directly at the near-tie failures in Q1 and
Q2, which are mostly cases where a sequential plan looked marginally cheaper
than combining by chance.

- **Usage:** `--tie-tolerance t` on `jev-optimize` and `jev-benchmark`, and
  `tie_tolerance=` on `choose_plan` and `simulate_optimizer`.
- **Default:** t = 0, the original rule. At t = 0 the Milestone 6 replays
  reproduce byte for byte, and the extra output fields appear only when
  t > 0.

![Tie tolerance](../../results/milestone7/failure-analysis/tie_tolerance.png)

Results for cheap k20 g5, all 13 queries, mean over queries:

| Objective | t | Picked oracle | Mean regret | Cost vs. always-combined |
|---|---|---|---|---|
| Tokens | 0 | 70% | +1.5% | +9.0% |
| | 0.02 | 79% | +1.2% | +7.2% |
| | **0.05** | **82%** | **+0.9%** | **+6.6%** |
| | 0.10 | 85% | +0.7% | +5.4% |
| Runtime | 0 | 73% | +5.8% | +13.7% |
| | 0.05 | 83% | +3.9% | +10.8% |
| | 0.10 | 88% | +2.7% | +9.0% |

Cost vs. always-combined by dataset, tokens (mean over its queries):

| Dataset | t = 0 | t = 0.05 | t = 0.10 |
|---|---|---|---|
| GoEmotions (near-ties) | +21.3% | +14.8% | +11.5% |
| Movie | +10.8% | +9.5% | +9.5% |
| Cars | +5.0% | +3.6% | +2.9% |
| Medical | +0.4% | +0.6% | +0.7% |
| Medical `skin_detailed AND fever` (sequential is truly 5.3% cheaper) | **−1.9%** | −1.2% | −0.6% |

- **The tolerance helps wherever plans are near-tied,** most on GoEmotions,
  and it never makes the *mean* regret worse.
- **It costs part of the one genuine sequential win.** On `skin_detailed`, the
  saving vs. always-combined shrinks from 1.9% to 1.2% at t = 0.05 and to
  0.6% at t = 0.10, because the true margin (5.3%) is close to the tolerance.
- **It cannot fix the zero-pass failures.** Their predicted saving (15–23%)
  exceeds any reasonable tolerance, so the worst token regret stays at +17.4%.
- **Recommendation: t = 0.05.** It captures most of the gain on near-tied
  queries (oracle picks 70% → 82%, mean regret 1.5% → 0.9%) and keeps more
  than half of the real saving on the costly-predicate query. Raising t
  further only pays off if genuine sequential wins below about 10% do not
  matter for the workload.

## 6. Answers to the proposal's questions

1. **When does the optimizer select the correct strategy?** When the plans
   are clearly apart under a stable cost measure. With tokens, it picks the
   oracle 88% of the time at gaps of 10% or more. Below a 5% gap it often
   misses, but a miss costs at most 4.5%. With runtime it is unreliable even
   at large gaps, because single-question latency estimated from a few calls
   is too noisy.
2. **Where do its estimates fail?**
   - **Zero-pass and near-zero samples on selective filters:** an 88% failure
     rate for zero-pass samples. Together with one guard false alarm, they
     account for the only token failures costing 15% or more.
   - **Selection bias** (the optimizer's curse) on near-ties.
   - **Latency noise** under the runtime objective.

   The per-plan estimates themselves are unbiased (oracle-plan error −1.2% to
   +0.2%).
3. **Does combining conditions affect answer quality?** Not measurably. At
   most 0.33% of AND answers change, with no significant direction. Every
   flip is a row where Jev was already within 0.07 of the threshold.

## 7. Future work

- **Adaptive re-optimization** (the proposal's "if time permits"): re-choose
  the plan as observed pass rates come in. It can be simulated on the
  existing replays with no API calls, and it would directly address the
  zero-pass failures, because a filter estimated at 0 would be revealed
  within the first few executed rows.
- **Zero-pass protection:** estimate selectivity with a smoothed or
  upper-bound value (for example the Wilson interval from Milestone 3) when
  ranking which filter goes first.
- **A less sensitive quality guard:** for example, ignore guard-row
  disagreements where the separate probability is near the threshold, or
  require more than one disagreement. This would remove the false alarms in
  Q2 without weakening detection of large quality changes.

## 8. Code map

| File | Role |
|---|---|
| `src/jev_milestone_7/analysis.py` | `jev-failure-analysis`: Q1–Q3, cause tagging, tie-tolerance sweep, report |
| `src/jev_milestone_7/plot.py` | Optional plots |
| `src/jev_milestone_4/optimizer.py` | `choose_plan(..., tie_tolerance=0.0)` (additive) |
| `src/jev_milestone_4/cli.py`, `src/jev_milestone_5/benchmark.py` | `--tie-tolerance` flag (default 0) |
| `src/jev_milestone_5/replay.py` | `simulate_optimizer(..., tie_tolerance=0.0)`, which also returns its `estimates` (additive) |
| `tests/test_milestone7.py` | Offline tests: tolerance rule and guard precedence, unchanged t = 0 output, reproducing Milestone 6 choices, McNemar and guard power, gap, cause tagging, command |

Existing behavior is unchanged: the full test suite passes, and the
Milestone 6 replay files reproduce byte for byte at t = 0.
