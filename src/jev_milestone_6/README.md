# Milestone 6: expanded experimental evaluation

Implements the proposal's 11/19 milestone: "Run experiments over multiple
datasets/queries with different filter selectivities and combinations. Measure
cost, runtime, model calls, and result quality."

Run commands from the repository root with the existing uv project. This
milestone adds:

1. **Two new datasets with four queries each:**
   - SemBench Medical: 1,200 patient symptom descriptions, with gold labels
     from a documented diagnosis mapping;
   - SemBench Cars: 600 real NHTSA vehicle complaints, with gold labels filed
     with each complaint.

   Together they cover the proposal's selectivity cases that earlier
   milestones missed.
2. **Runtime as a measured objective.** Every dataset is replayed with both
   `--objective input_tokens` and `--objective latency`, and all reports
   include USD.
3. **A cross-dataset summary** (`jev-summary`): one table of calls, tokens,
   USD, runtime and F1 for every query and strategy. This is the core table for
   the report.

Analysis of *why* the optimizer fails, combined vs. separate answer quality,
and adaptive re-optimization belong to the 11/26 milestone (Milestone 7).

## 1. Coverage of the proposal's cases

| Proposal case | Query | Pass rates (gold) | AND positives |
|---|---|---|---|
| One condition much more selective | Movie `acting_quality AND positive` (M2–M5) | 0.21 / 0.71 | 14 / 100 |
| | **Medical `infectious AND respiratory`** | 0.38 / 0.17 | 100 / 1,200 |
| | **Cars `crash AND brakes`** | 0.50 / 0.10 | 39 / 600 |
| High selectivity, strongly correlated | **Cars `crash AND injury`** (129 of 131 injuries are crashes) | 0.50 / 0.22 | 129 / 600 |
| Similar selectivity | GoEmotions pairs (M5; rare, 0–1 positives) | 0.04–0.09 | 0–1 / 100 |
| | **Medical `skin AND fever`** | 0.21 / 0.25 | 45 / 1,200 |
| | **Cars `injury AND airbags`** | 0.22 / 0.17 | 71 / 600 |
| Individual conditions vary in cost | **Medical `skin_detailed AND fever`** | 0.21 / 0.25 | 45 / 1,200 |
| Several conditions in one query | GoEmotions three-filter query (M5) | 0.04–0.09 | 0 / 100 |
| | **Medical `infectious AND fever AND skin`** | 0.38 / 0.25 / 0.21 | 45 / 1,200 |
| | **Cars `crash AND injury AND airbags`** | 0.50 / 0.22 / 0.17 | 71 / 600 |

## 2. Dataset: SemBench Medical symptom text

- **Source:** SemBench at the pinned revision
  `c4b2bcff3a5907148f504cfb6faea4c6d3f90e8f`, the same one as the Movie data:
  - `files/medical/data/text_symptoms_data.csv`: 1,200 free-text symptom
    descriptions, median 170 characters;
  - `files/medical/data/patient_data_with_labels.csv`: joined on `patient_id`
    for `text_diagnosis`.
- **Contents:** 24 diagnoses with exactly 50 rows each, and no missing or
  duplicate joins. 47 rows repeat another row's text; they are kept as-is.
- **Why this scenario:** it is the only other SemBench scenario with text data
  in the repository. `movie` has only the sentiment label, `ecomm` and `cars`
  keep their data outside the repo, and `animals`, `mmqa` and the other medical
  tables are images or audio.

### Predicates and gold labels

The rules live in [`data/medical/categories.json`](../../data/medical/categories.json),
including every borderline decision. A test checks that the committed data
matches them.

| Predicate | Prompt | Gold rule | Gold rate |
|---|---|---|---|
| `skin` | "Do these symptoms describe a skin condition?" | diagnosis ∈ {acne, chicken pox, fungal infection, impetigo, psoriasis} | 0.208 |
| `infectious` | "Do these symptoms suggest an infectious disease?" | diagnosis ∈ {chicken pox, common cold, dengue, fungal infection, impetigo, malaria, pneumonia, typhoid, urinary tract infection} | 0.375 |
| `respiratory` | "Do these symptoms suggest a respiratory condition?" | diagnosis ∈ {allergy, bronchial asthma, common cold, pneumonia} | 0.167 |
| `fever` | "Does the patient report a fever or high temperature?" | a sentence of the text mentions fever or temperature and is not about low, changing or fluctuating temperature | 0.252 |
| `skin_detailed` | the `skin` question plus a ~100-word definition | same as `skin` | 0.208 |

- **Category gold labels come from a rule-based mapping, not from human
  annotation.**
  Allergy and drug reaction can cause rashes but are not counted as skin
  conditions, and jaundice is not counted as infectious. Some of Jev's
  "errors" on these predicates are therefore disagreements with a defensible
  but debatable mapping.
- **`fever` is labeled from the text, because it is a symptom and not a
  diagnosis.** Checking the rule on the data found and fixed two problems
  before any API call:
  - The plural "fevers" / "high temperatures" was missed, affecting 8 rows.
  - "Low temperatures", "changes in temperature" and "fluctuating temperature"
    were wrongly counted as fever, affecting 9 rows.

  After the fixes, a hand check of 30 random positives and 30 random
  negatives found no errors. Every row whose only cue is "temperature" was
  also reviewed. Chills, shivering or sweating alone are deliberately *not*
  fever. If Jev says yes to those, it counts as a false positive, and that is a
  real ambiguity in the predicate.
- **`skin_detailed` asks the same question as `skin` with a prompt about five
  times longer.** Comparing `med-cost` with `med-sim` isolates what a costlier
  predicate does to plan choice. The detailed prompt may also change accuracy,
  which is reported.
- **The model sees only `text`.** `diagnosis` and `patient_id` stay on each
  record for the failure analysis in Milestone 7, and a test checks that the
  runner sends nothing else.

## 2b. Dataset: SemBench Cars, NHTSA complaint text

- **Source:** SemBench's Cars scenario takes its text complaints from
  `nhtsa_component_classification.csv`, inside `nhtsa-dataset.zip` on Google
  Drive (file ID `1ER5pooCIi2q6ZTYUrJw_ha_X3byNQB9M`, the ID SemBench's own
  `src/scenario/cars/preparation/generate_data.py` uses). It holds 157,269
  real complaints filed with the US NHTSA in 2016–2026, each with a narrative
  of more than 50 words.
- **Pinning:** Drive files have no revisions, so `jev-prepare-cars` pins the
  zip and the CSV by SHA-256 and refuses to build if either changes. The
  download uses only the Python standard library.
- **Gold labels:** the fields filed with each complaint, defined in
  [`data/cars/predicates.json`](../../data/cars/predicates.json). The team made
  no labeling decisions, which makes this the only new dataset whose gold
  labels are independent of us.

| Predicate | Prompt | Gold | Source rate | Sample rate |
|---|---|---|---|---|
| `crash` | "Does this vehicle complaint describe a crash, accident, or collision?" | `crash == True` | 0.049 | 0.500 |
| `injury` | "Does this vehicle complaint report that someone was injured?" | `numberOfInjuries > 0` | 0.031 | 0.218 |
| `airbags` | "Is this vehicle complaint mainly about the airbags?" | `component_class == AIR BAGS` | 0.039 | 0.168 |
| `brakes` | "Is this vehicle complaint mainly about the service brakes (the regular braking system)?" | `component_class == SERVICE BRAKES` | 0.071 | 0.100 |

- **The sample is enriched.** It has 300 crash and 300 non-crash complaints
  (seed 42), because crash, injury and fire are rare in the source. Selectivity
  is a property of the data being queried, so this is a legitimate evaluation
  set, but its pass rates are not the source rates. Fire was dropped: even in
  the enriched sample it has too few positives for an AND query.
- **The predicates are strongly correlated.** 129 of the 131 injury complaints
  are crashes, and every injury-plus-airbag complaint is a crash. This tests
  how the optimizer's sample-based joint estimates handle filters that are
  not independent, which is realistic for real queries.
- **Gold caveats:** the flags are self-reported, so a narrative can describe a
  crash the flag does not record, or the reverse. Each complaint has one
  `component_class` even when several components are involved, which is why
  the component prompts say "mainly about".
- **Long text:** narratives are long (median 651 characters, vs. 170 for
  Medical). The shared text dominates each call's tokens, so this tests the
  combined-vs-separate trade-off at a different text length.
- **What Jev sees:** only `text`, the narrative. The metadata fields
  (`component_class`, `numberOfInjuries`, `make`, `model`, `modelYear`,
  `crash_flag`) stay on the record for analysis. The VIN is not kept at all.

## 3. Setup and offline checks

```bash
uv sync --locked
uv run pytest -q
```

The dataset is committed. To rebuild it, delete the five `data/sembench_medical*`
and `data/medical_task.json` files and run:

```bash
uv run jev-prepare-medical   # one pinned, blobless SemBench fetch; 0 API calls
```

The command writes:
- `data/sembench_medical.jsonl` (1,200 rows) and its manifest;
- `data/sembench_medical_pilot.jsonl`, a stratified 96-row subset (4 rows per
  diagnosis, seed 42) used both as the pilot and as the small-input replay;
- `data/medical_task.json`.

It never overwrites existing files.

`uv run jev-prepare-cars` rebuilds the Cars data the same way. It downloads
46 MB, verifies the pinned hashes, and writes `data/sembench_cars.jsonl` (600
rows), `data/sembench_cars_pilot.jsonl` (40 rows: 20 crash, 20 non-crash, a
subset of the 600) and `data/cars_task.json`.

## 4. Run sequence

Put `TYPESAFE_API_KEY` in `.env`. Steps A and B are the only ones that call
the API.

```bash
# A. Pilot: 96 rows x (5 filters + 4 queries) = 864 calls
uv run jev-collect --input data/sembench_medical_pilot.jsonl --task data/medical_task.json \
  --query skin,fever --query infectious,respiratory --query infectious,fever,skin \
  --query skin_detailed,fever --max-api-calls 900 \
  --input-usd-per-million 0.042 --output-usd-per-million 0 \
  --pricing-source "https://docs.typesafe.ai/models; checked 2026-11-09; Jev 1.14" \
  --output-dir results/milestone6/medical-pilot-collect

# B. Full collection: 1,200 x 9 = 10,800 calls (took 16.4 min, about $0.16)
uv run jev-collect --input data/sembench_medical.jsonl --task data/medical_task.json \
  --query skin,fever --query infectious,respiratory --query infectious,fever,skin \
  --query skin_detailed,fever --max-api-calls 10800 \
  --input-usd-per-million 0.042 --output-usd-per-million 0 \
  --pricing-source "https://docs.typesafe.ai/models; checked 2026-11-09; Jev 1.14" \
  --output-dir results/milestone6/medical-collect
```

```bash
# A2. Cars pilot: 40 rows x (4 filters + 4 queries) = 320 calls
uv run jev-collect --input data/sembench_cars_pilot.jsonl --task data/cars_task.json \
  --query crash,injury --query crash,brakes --query injury,airbags --query crash,injury,airbags \
  --max-api-calls 400 \
  --input-usd-per-million 0.042 --output-usd-per-million 0 \
  --pricing-source "https://docs.typesafe.ai/models; checked 2026-11-09; Jev 1.14" \
  --output-dir results/milestone6/cars-pilot-collect

# B2. Cars full collection: 600 x 8 = 4,800 calls (took 7.1 min, about $0.10)
uv run jev-collect --input data/sembench_cars.jsonl --task data/cars_task.json \
  --query crash,injury --query crash,brakes --query injury,airbags --query crash,injury,airbags \
  --max-api-calls 4800 \
  --input-usd-per-million 0.042 --output-usd-per-million 0 \
  --pricing-source "https://docs.typesafe.ai/models; checked 2026-11-09; Jev 1.14" \
  --output-dir results/milestone6/cars-collect
```

Steps C–E make 0 API calls:

```bash
# C. Medical replays, all 1,200 rows, for both objectives
for obj in input_tokens latency; do
uv run jev-benchmark --input data/sembench_medical.jsonl --label sembench-medical \
  --calls results/milestone6/medical-collect/*/calls.jsonl \
  --query skin,fever --query infectious,respiratory --query infectious,fever,skin \
  --query skin_detailed,fever --guard-rows 3 5 10 --objective $obj \
  --input-usd-per-million 0.042 --output-usd-per-million 0 \
  --output-dir results/milestone6/medical-replay-$obj
done


# C2. Cars replays, both objectives
for obj in input_tokens latency; do
uv run jev-benchmark --input data/sembench_cars.jsonl --label sembench-cars \
  --calls results/milestone6/cars-collect/*/calls.jsonl \
  --query crash,injury --query crash,brakes --query injury,airbags --query crash,injury,airbags \
  --guard-rows 3 5 10 --objective $obj \
  --input-usd-per-million 0.042 --output-usd-per-million 0 \
  --output-dir results/milestone6/cars-replay-$obj
done

# D. Small-input replays: the same recorded calls on the 96-row and 40-row subsets
uv run jev-benchmark --input data/sembench_medical_pilot.jsonl --label sembench-medical-96 \
  --calls results/milestone6/medical-collect/*/calls.jsonl \
  --query skin,fever --query infectious,respiratory --query infectious,fever,skin \
  --query skin_detailed,fever --guard-rows 5 \
  --input-usd-per-million 0.042 --output-usd-per-million 0 \
  --output-dir results/milestone6/small-input/medical96-replay-input_tokens
uv run jev-benchmark --input data/sembench_cars_pilot.jsonl --label sembench-cars-40 \
  --calls results/milestone6/cars-collect/*/calls.jsonl \
  --query crash,injury --query crash,brakes --query injury,airbags --query crash,injury,airbags \
  --guard-rows 5 --input-usd-per-million 0.042 --output-usd-per-million 0 \
  --output-dir results/milestone6/small-input/cars40-replay-input_tokens

# E. Cross-dataset summary (the glob matches the 8 full replays, not small-input/)
uv run jev-summary --reports results/milestone6/*-replay-* --output-dir results/milestone6/summary
```

The Movie and GoEmotions replays in `results/milestone6/{movie,goemotions}-replay-*`
were already generated from the calls recorded in Milestones 2, 4 and 5, with
0 calls. Their token-objective results match the Milestone 5 reports exactly,
and they add USD and the runtime objective. The command used was:

```bash
uv run jev-benchmark --input data/sembench_movie_verified.jsonl --label sembench-movie \
  --calls results/milestone2-sembench/calls.jsonl \
  results/milestone4/sembench-k20-seed42-all/execution/calls.jsonl \
  results/milestone4/sembench-k20-seed42-all/sample/calls.jsonl \
  --query acting_quality,positive --guard-rows 3 5 10 --objective $obj \
  --input-usd-per-million 0.042 --output-usd-per-million 0 \
  --output-dir results/milestone6/movie-replay-$obj
uv run jev-benchmark --input data/sample.jsonl --label goemotions \
  --calls results/milestone5/goemotions-collect/*/calls.jsonl \
  --query gratitude,admiration --query admiration,optimism --query gratitude,optimism \
  --query gratitude,admiration,optimism --guard-rows 3 5 10 --objective $obj \
  --input-usd-per-million 0.042 --output-usd-per-million 0 \
  --output-dir results/milestone6/goemotions-replay-$obj
```

- **If a run fails:** `jev-collect` keeps partial results and marks the
  manifest `failed`. Rename the folder and rerun.
- **If the full run hits rate limits:** rebuild a 600-row stratified subset
  with `jev-prepare-medical --per-diagnosis 25 --subset-output ...` and collect
  that instead, then record the change here.
- **Prompts and threshold are frozen.** After the pilot, a prompt may change
  only if it is clearly misread, and the change must be recorded here. The
  0.5 threshold is never tuned. Both pilots were clean, so **no prompt was
  changed.**
- **What was actually run (2026-12-04):** all four collections completed with
  0 errors and resolved to `jev-1.14.0`: 864 + 10,800 + 320 + 4,800 =
  16,784 calls, 6.55 M input tokens, about $0.28 at the documented rate.

## 5. Outputs

| Path | Contents |
|---|---|
| `results/milestone6/{medical,cars}-{pilot-,}collect/` | Recorded calls: `independent/` (all one-question filters) and one `combined-*` folder per query, each with `calls/decisions/runs.jsonl`, plus `manifest.json` |
| `results/milestone6/small-input/` | Replays of the 96-row Medical and 40-row Cars subsets |
| `results/milestone6/<dataset>-replay-<objective>/` | `jev-benchmark` output: `baselines.csv`, `optimizer_summary.csv`, `optimizer_runs.csv`, `projection.csv`, `summary.json`, `report.md`, `manifest.json` |
| `results/milestone6/summary/` | `summary.md` (the report table), `baselines.csv`, `optimizer.csv`, `milestone7_handoff.csv`, `manifest.json` |

### How to read `summary.md`

- **Baseline table:** every strategy on all rows, with exact calls, input
  tokens and USD, runtime (the sum of the recorded per-call latencies, as in
  serial execution) and F1 against gold. ★ marks the cheapest plan by tokens
  (the oracle). Best and worst fixed orders are chosen by tokens.
- **Optimizer table:** cheap sampling, k = 20, g = 5, mean over 20 seeds, once
  per objective. "vs X" is the optimizer's total cost, including sampling,
  relative to strategy X; negative is cheaper. "Picked oracle" is the
  fraction of seeds that chose the cheapest plan.
- **Runtime caveat:** Milestone 3 showed per-call latency drifts about ±15%
  between runs, while token counts are exact. Runtime comparisons within one
  replay are consistent, because every plan uses the same recorded calls.
  Absolute runtimes are not reproducible to better than that.

## 6. Results

### Already available: Movie and GoEmotions with runtime (0 calls)

From `results/milestone6/{movie,goemotions}-replay-*`, optimizer cheap,
k = 20, g = 5, 20 seeds:

| Query | Objective | Picked oracle | vs always-combined | vs best order | vs always-separate |
|---|---|---|---|---|---|
| Movie `acting_quality AND positive` | tokens | 95% | +10.8% | +0.4% | −41.3% |
| | runtime | 70% | +17.7% | +5.3% | −38.9% |
| GoEmotions `gratitude AND admiration` | tokens | 45% | +19.3% | +15.8% | −37.0% |
| | runtime | 70% | +18.9% | +5.3% | −43.1% |
| GoEmotions three filters | tokens | 10% | +27.7% | +28.8% | −52.6% |
| | runtime | 50% | +24.3% | +22.1% | −56.9% |

- **Runtime follows calls, not tokens.** Always-separate takes about 2× the
  runtime of always-combined on two filters and about 2.9× on three, close to
  the call ratio. Combining saves wall-clock time as well as tokens.
- **Under the runtime objective, the optimizer's choice is noisier where the
  plans are clearly apart.** On Movie it picks the oracle 70% of the time,
  vs. 95% under tokens, because per-call latency varies much more than token
  counts. On the near-tied GoEmotions queries it picked the oracle more
  often, but those plans are within a few percent of each other.

### 1. Medical and Cars predicates (one question per call, all rows)

| Dataset | Predicate | Jev pass rate | Gold rate | Precision | Recall | F1 |
|---|---|---|---|---|---|---|
| Medical | `fever` | 0.256 | 0.252 | 0.977 | 0.993 | **0.985** |
| | `skin` | 0.227 | 0.208 | 0.824 | 0.896 | 0.858 |
| | `skin_detailed` | 0.214 | 0.208 | 0.844 | 0.868 | 0.856 |
| | `respiratory` | 0.205 | 0.167 | 0.785 | 0.965 | 0.865 |
| | `infectious` | 0.543 | 0.375 | 0.626 | 0.907 | **0.740** |
| Cars | `crash` | 0.468 | 0.500 | 1.000 | 0.937 | **0.967** |
| | `injury` | 0.187 | 0.218 | 0.902 | 0.771 | 0.831 |
| | `airbags` | 0.117 | 0.168 | 0.957 | 0.663 | 0.784 |
| | `brakes` | 0.130 | 0.100 | 0.526 | 0.683 | **0.594** |

Most of the low scores reflect how the gold labels were defined, not misread
prompts. The hidden metadata shows why:
- **`infectious` over-predicts.** Its false positives are dominated by
  bronchial asthma and jaundice: all 50 rows of each, and in this dataset
  their texts almost always mention fever. Next come acne (35), allergy (30)
  and cervical spondylosis (28). Our mapping counts none of these as
  infectious.
- **`brakes` has low precision.** Many of its false positives are complaints
  NHTSA filed under another component but which do involve braking: airbags
  (12) and speed control (7). Each complaint has only one `component_class`.
- **`crash` misses.** The 19 misses are narratives that do not describe a
  crash even though the filed flag says so, which is noise in the
  self-reported flag.
- **The long `skin_detailed` prompt barely changed accuracy:** F1 0.856 vs.
  0.858.

Jev's pass rate is still within 0.05 of gold for every predicate except
`infectious`. This matters most to the optimizer, which uses Jev's pass rate,
not the gold rate.

### 2. Cross-dataset table (headline)

The full table, with all four datasets, both objectives, calls, tokens, USD,
runtime and F1, is in
[`results/milestone6/summary/summary.md`](../../results/milestone6/summary/summary.md).
The new queries, on all rows, input tokens (★ = cheapest):

| Query | Always-combined | Best fixed order | Worst fixed order | Always-separate | Optimizer (cheap, k20, g5) vs always-combined | Picked oracle |
|---|---|---|---|---|---|---|
| Med `skin AND fever` | **396,107** ★ | 461,366 | 475,209 | 753,814 | +0.8% | 100% |
| Med `infectious AND respiratory` | **393,707** ★ | 453,955 | 581,204 | 751,414 | +1.6% | 95% |
| Med `infectious AND fever AND skin` | **414,107** ★ | 473,851 | 679,610 | 1,129,521 | +1.1% | 100% |
| Med `skin_detailed AND fever` | 538,907 | **511,742** ★ | 599,460 | 896,614 | **−1.9%** | 70% |
| Cars `crash AND injury` | **295,681** ★ | 340,068 | 425,045 | 569,162 | +3.4% | 90% |
| Cars `crash AND brakes` | **298,681** ★ | 324,945 | 426,450 | 572,162 | +4.4% | 75% |
| Cars `injury AND airbags` | **293,881** ★ | 316,940 | 339,732 | 567,362 | +5.1% | 70% |
| Cars `crash AND injury AND airbags` | **305,881** ★ | 336,262 | 479,639 | 852,843 | +7.0% | 70% |

### 3. Results by proposal case

- **Very different selectivity:** Med `infectious AND respiratory`, Cars
  `crash AND brakes`. Combining wins, with the best order 15% (Medical) and 9%
  (Cars) more expensive. The opposite (commoner-first) order costs 28% and 31%
  more than rarer-first, so the ordering decision matters a lot whenever you
  run sequentially.
- **Similar selectivity:** Med `skin AND fever`, Cars `injury AND airbags`.
  The two fixed orders are within 3% (Medical) and 7% (Cars) of each other,
  so order barely matters. Combining wins by 16% and 8%.
- **Varying cost:** Med `skin_detailed AND fever` vs. `skin AND fever`.
  Running `fever` first used 5.0% fewer input tokens than always-combined.
  The optimizer used 1.9% fewer input tokens on average, including sampling.
  The ~100-word definition adds about 119 tokens to every combined call.
  Running `fever` first asks the long question only on the 26% of rows that
  Jev classified as reporting a fever.
  - That best order makes *more* calls than the other order (1,507 vs. 1,457)
    but uses fewer tokens, so the call and token objectives disagree here.
  - With a near-tie, the optimizer picked the oracle in only 70% of seeds.
- **Several conditions:** Med `infectious AND fever AND skin`, Cars `crash AND
  injury AND airbags`. Combining wins by 14% (Medical) and 10% (Cars) over the
  best order. The worst three-filter order costs 1.6× (Medical) and 1.6×
  (Cars) the combined plan.
- **High selectivity with correlated filters:** Cars `crash AND injury`, where
  injury nearly implies crash. The optimizer picked the oracle in 90% of seeds,
  and its mean prediction error stayed small (−2.3%). Correlation did not break
  the estimates, because cheap mode measures the joint pass rate on the sample
  instead of assuming independence. Prediction error across all Cars queries
  was −2% to −5%. It is negative because the optimizer picks the plan whose
  sampled cost happened to be lowest (the optimizer's curse from Milestone 5).

### 4. Runtime vs. token objective

- **Runtime follows the number of calls, not tokens.** One combined call takes
  about as long as one single question. Compared with always-combined, the
  best fixed order takes 1.3–2.0× the runtime, and always-separate takes
  2.2–4.7×. The ratios vary partly because latency drifted between
  collection runs (see the runtime caveat above). For example, on Med `infectious AND fever AND skin`: 77 s combined,
  152 s best order, 363 s separate. **Combining saves much more time than
  tokens.**
- **The optimizer is less reliable under the runtime objective**, because
  latency is noisy. Examples:
  - Med `skin AND fever`: 100% oracle picks under tokens, 75% under runtime;
  - Cars `injury AND airbags`: 70% vs. 60%;
  - Movie: 95% vs. 70%.

  Its mean prediction error under runtime reaches −16% on two Cars queries,
  vs. at most −5.2% under tokens. Token costs can be estimated from a sample;
  latency can only be estimated loosely.

### 5. Larger input: measured, not projected

The same recorded calls were replayed on small subsets (results in
`results/milestone6/small-input/`):

| Query | Optimizer vs. always-combined, small input | Same, full input | Projected at 1,000 rows from the small input |
|---|---|---|---|
| Med `skin AND fever` | +9.9% (96 rows) | +0.8% (1,200) | +0.9% |
| Med `infectious AND respiratory` | +12.7% | +1.6% | +2.3% |
| Med `infectious AND fever AND skin` | +15.7% | +1.1% | +2.1% |
| Med `skin_detailed AND fever` | +14.4% | −1.9% | −7.0% |
| Cars `crash AND injury` | +32.5% (40 rows) | +3.4% (600) | +3.8% |
| Cars `crash AND injury AND airbags` | +51.1% | +7.0% | +4.7% |

- **Sampling overhead is a fixed cost, and Milestone 5's projections hold up.**
  On the three Medical queries where combining wins, the projected overhead
  (+0.9% to +2.3%) matches the measured overhead at 1,200 rows (+0.8% to
  +1.6%).
- **The projection is too optimistic near a tie.** On `skin_detailed AND
  fever` it projected −7.0%, but the measured saving was −1.9%. At full size
  the plans are close enough that the optimizer picked the best one in only
  70% of seeds, and a projection that assumes a fixed choice cannot capture
  that.

### 6. Combined vs. separate answers

The table compares final AND answers from combined and separate calls for the
eight Medical and Cars queries.

| Query | AND answer differs | Single-filter answers that flip |
|---|---|---|
| Med `skin AND fever` | 2 / 1,200 (0.2%) | skin 4 |
| Med `infectious AND respiratory` | 3 / 1,200 (0.2%) | infectious 11, respiratory 3 |
| Med `infectious AND fever AND skin` | 2 / 1,200 (0.2%) | infectious 12, skin 3, fever 1 |
| Med `skin_detailed AND fever` | 0 / 1,200 | fever 1 |
| Cars `crash AND brakes` | 2 / 600 (0.3%) | brakes 2 |
| Cars `crash AND injury` | 0 / 600 | none |
| Cars `injury AND airbags` | 1 / 600 (0.2%) | airbags 1 |
| Cars `crash AND injury AND airbags` | 1 / 600 (0.2%) | airbags 1 |

On Medical and Cars, combining changed at most 0.3% of final answers, rounded
to one decimal place. The absolute F1 difference was at most 0.03. Combined
and separate F1 were 0.795 and 0.824 on Medical `infectious AND fever AND skin`,
and 0.679 and 0.667 on Cars `injury AND airbags`. The `infectious` predicate
had the most individual answer changes.

On GoEmotions `gratitude AND optimism`, combined F1 was 0.500 and separate F1
was 0.667. The 100-row sample contained one gold-positive row, so a change on
one row can substantially affect F1.

### 7. Hand-off for Milestone 7

`results/milestone6/summary/milestone7_handoff.csv` lists every seed (cheap,
k = 20, g = 5) where the optimizer chose a non-oracle plan or its prediction
missed by more than 10%. There are 195 seed-runs in total:

| Dataset | Under tokens | Under runtime |
|---|---|---|
| Movie (1 query) | 1 / 20 | 7 / 20 |
| GoEmotions (4 queries) | 50 / 80 | 41 / 80 |
| Medical (4 queries) | 12 / 80 | 30 / 80 |
| Cars (4 queries) | 23 / 80 | 31 / 80 |

Most of the token-objective failures are on near-tied queries, where a wrong
pick costs little (GoEmotions, and Med `skin_detailed AND fever`).

### Summary: what Milestone 6 shows

1. **Always-combined used the fewest input tokens on 11 of 13 queries and had
   the lowest serial replay runtime on all 13.** The best sequential plan used
   0.85% fewer tokens on GoEmotions `gratitude AND admiration AND optimism`
   and 5.0% fewer on Medical `skin_detailed AND fever`. On the latter query,
   combining took about half the serial runtime of the cheapest sequential plan.
2. **The sample-based optimizer is a safe default at realistic sizes.** At
   600–1,200 rows it is within +0.8% to +7% of always-combined, beats it on
   the costly-predicate query, and saves 41–63% vs. always-separate and
   9–38% vs. the worst fixed order. Its overhead shrinks as the input grows,
   as projected.
3. **Filter order matters only when you run sequentially.** Rarer-first beats
   the opposite order by up to 31% on very different selectivities, and by
   about 3–7% when the selectivities are similar.
4. **On Medical and Cars, combining changed at most 0.3% of final answers**
   after rounding. On GoEmotions `gratitude AND optimism`, the F1 difference
   was 0.167 with one gold-positive row.

## 7. Code map

| File | Role |
|---|---|
| `src/jev_milestone_6/prepare_medical.py` | `jev-prepare-medical`: pinned fetch, join, rule-based gold labels, stratified subset, task file, manifests |
| `src/jev_milestone_6/prepare_cars.py` | `jev-prepare-cars`: pinned Drive download, hash checks, NHTSA-field gold labels, enriched sample, pilot subset |
| `data/cars/predicates.json` | Cars prompts and gold-label fields |
| `src/jev_milestone_6/summary.py` | `jev-summary`: cross-dataset table from `jev-benchmark` outputs |
| `data/medical/categories.json` | Gold-label rules and borderline decisions |
| `tests/test_milestone6.py` | Offline tests: Medical and Cars label rules, the pinned-hash check, join failures, subset, task validation, text-only model input, the committed data matching the rules, summary |

No Milestone 1–5 code was changed.
