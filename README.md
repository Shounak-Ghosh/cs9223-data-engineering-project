# cs9223-data-engineering-project
CS9223 Data Engineering Project with Prof. Juliana Freire

# Setup Instructions
Install `uv` package manager if not already done so:
```
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Set up environment by doing the following: 
```bash
uv sync
# Commit the generated uv.lock file to pin dependency versions for teammates.
cp .env.example .env
# Edit .env and replace the placeholder with your key.
```

# Milestone 2

Compare independent, combined, and fixed-order sequential semantic AND queries:

```bash
uv sync --locked
uv run jev-experiment --dry-run
uv run pytest -q
```

See [Milestone 2 instructions](src/jev_milestone_2/README.md) for live runs,
explicit filter orders, cost rates, artifacts, and quality interpretation.

# Milestone 3

Estimate each filter's selectivity, tokens, and latency from a small sample and
compare the estimates with full-data measurements:

```bash
uv sync --locked
uv run pytest -q
uv run jev-filter-profile --help
```

See [Milestone 3 instructions](src/jev_milestone_3/README.md) for the run
sequence, outputs, results, and the recommended sample size (k = 20).

# Milestone 4

Sample-based cost optimizer: estimate filter costs and selectivities from a seeded
sample, choose the cheapest filter order or the combined plan (with a quality
guard), execute it, and compare predicted with actual cost:

```bash
uv sync --locked
uv run pytest -q
uv run jev-optimize --input data/sembench_movie_verified.jsonl \
  --task data/verified_task.json --dry-run
```

See [Milestone 4 instructions](src/jev_milestone_4/README.md) for the cost model,
quality guard, live runs, outputs, and interpretation.

# Milestone 5

Initial end-to-end experiments: replay the optimizer against always-combined and
every fixed order over many seeds with no new API calls, and a cheaper sampling
mode (`--sample-mode cheap`) that halves the optimizer's sampling overhead:

```bash
uv sync --locked
uv run pytest -q
uv run jev-benchmark --input data/sembench_movie_verified.jsonl \
  --calls results/milestone2-sembench/calls.jsonl \
  --query acting_quality,positive --output-dir /tmp/sembench-replay
```

See [Milestone 5 instructions](src/jev_milestone_5/README.md) for the replay
checks, cheap sampling, live runs, outputs, and results.

# Milestone 6

Expanded evaluation: two new SemBench datasets, Medical (1,200 symptom descriptions)
and Cars (600 NHTSA vehicle complaints), with four queries each covering the
proposal's selectivity cases, runtime measured
alongside cost, and one cross-dataset summary table:

```bash
uv sync --locked
uv run pytest -q
uv run jev-collect --input data/sembench_medical.jsonl --task data/medical_task.json \
  --query skin,fever --query infectious,respiratory --query infectious,fever,skin \
  --query skin_detailed,fever --max-api-calls 10800 --dry-run
```

See [Milestone 6 instructions](src/jev_milestone_6/README.md) for the dataset and
label rules, run sequence, outputs, and results.

# Milestone 7

Failure analysis (0 API calls): when the optimizer picks the right plan, where its
sample-based estimates fail, and whether combining questions changes Jev's answers,
plus a tie-tolerance refinement (`--tie-tolerance`, default 0 = unchanged):

```bash
uv sync --locked
uv run pytest -q
uv run jev-failure-analysis --reports results/milestone6/*-replay-* \
  --output-dir /tmp/failure-analysis
```

See [Milestone 7 instructions](src/jev_milestone_7/README.md) for the findings,
failure-case tables, plots, and the tie-tolerance results.
