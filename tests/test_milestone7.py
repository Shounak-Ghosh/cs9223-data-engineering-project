import csv
import json
import math
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

from jev_milestone_4.optimizer import choose_plan
from jev_milestone_5.replay import simulate_optimizer
from jev_milestone_7.analysis import (
    conditions,
    detection_probability,
    load_replay,
    main,
    mcnemar_exact,
    rows_for_detection,
    tag_causes,
    true_gap,
)
from test_optimizer import sample_estimates

ROOT = Path(__file__).resolve().parents[1]
MOVIE = ROOT / "results" / "milestone6" / "movie-replay-input_tokens"


@pytest.fixture(autouse=True)
def stub_sdk(monkeypatch):
    monkeypatch.setitem(
        sys.modules,
        "typesafe_sdk",
        SimpleNamespace(Noul=lambda **kw: kw, TypeSafeError=RuntimeError),
    )


def near_tie_estimates(combined_tokens=124, combined_flip=None):
    # a passes 2/10, b 8/10; a-first costs 100 + 0.2 * 100 = 120 tokens per row.
    _, _, _, est = sample_estimates(
        {"a": {0, 1}, "b": set(range(8))},
        10,
        {"a": 100, "b": 100},
        combined_tokens,
        combined_flip=combined_flip,
    )
    return est


# Tie tolerance


def test_tie_tolerance_prefers_combined_only_within_margin():
    est = near_tie_estimates()  # combined 124 vs best sequential 120 (+3.3%)
    pick = lambda t: choose_plan(  # noqa: E731
        est, objective="input_tokens", agreement_threshold=0.95, tie_tolerance=t
    )
    assert pick(0)["chosen"] == "sequential:a,b"
    assert pick(0.02)["chosen"] == "sequential:a,b"  # 3.3% gap is outside 2%
    assert pick(0.05)["chosen"] == "combined:a,b"
    assert pick(0.05)["tie_override"] is True
    assert pick(0.02)["tie_override"] is False


def test_tie_tolerance_never_overrides_the_quality_guard():
    est = near_tie_estimates(combined_flip="b")
    choice = choose_plan(
        est, objective="input_tokens", agreement_threshold=0.95, tie_tolerance=1.0
    )
    assert choice["chosen_strategy"] == "sequential"


def test_zero_tolerance_output_is_unchanged():
    est = near_tie_estimates()
    default = choose_plan(est, objective="input_tokens", agreement_threshold=0.95)
    explicit = choose_plan(
        est, objective="input_tokens", agreement_threshold=0.95, tie_tolerance=0
    )
    assert default == explicit
    assert "tie_tolerance" not in default and "tie_override" not in default


@pytest.mark.parametrize("bad", [-0.01, math.inf, math.nan])
def test_invalid_tolerance_rejected(bad):
    with pytest.raises(ValueError):
        choose_plan(
            near_tie_estimates(),
            objective="input_tokens",
            agreement_threshold=0.95,
            tie_tolerance=bad,
        )


def test_replay_with_zero_tolerance_reproduces_milestone6(monkeypatch):
    monkeypatch.chdir(ROOT)
    replay = load_replay(MOVIE)
    filters = replay["queries"][0]
    gold = {r["id"]: int(all(r["gold"][f] for f in filters)) for r in replay["records"]}
    with (MOVIE / "optimizer_runs.csv").open() as fh:
        recorded = {
            int(r["seed"]): r["chosen"]
            for r in csv.DictReader(fh)
            if r["mode"] == "cheap" and r["guard_rows"] == "5" and r["k"] == "20"
        }
    for seed, chosen in recorded.items():
        kwargs = dict(
            k=20,
            seed=seed,
            mode="cheap",
            guard_rows=5,
            objective="input_tokens",
            agreement_threshold=0.95,
        )
        run = simulate_optimizer(
            replay["store"], filters, replay["records"], gold, **kwargs
        )
        assert run["chosen"] == chosen
        wide = simulate_optimizer(
            replay["store"],
            filters,
            replay["records"],
            gold,
            tie_tolerance=1.0,
            **kwargs,
        )
        if wide["combined_allowed"]:
            assert wide["chosen_strategy"] == "combined"


def test_benchmark_rejects_negative_tolerance(tmp_path):
    from jev_milestone_5.benchmark import main as benchmark

    with pytest.raises(SystemExit):
        benchmark(
            [
                "--input",
                "x.jsonl",
                "--calls",
                "c.jsonl",
                "--query",
                "a,b",
                "--tie-tolerance",
                "-0.1",
                "--output-dir",
                str(tmp_path / "out"),
            ]
        )


# Pure helpers


def test_mcnemar_exact():
    assert mcnemar_exact(0, 0) == 1.0
    assert mcnemar_exact(3, 3) == 1.0
    assert mcnemar_exact(5, 0) == pytest.approx(2 / 32)
    assert mcnemar_exact(0, 5) == mcnemar_exact(5, 0)
    assert mcnemar_exact(10, 0) < 0.01


def test_guard_power():
    assert detection_probability(0.01, 5) == pytest.approx(1 - 0.99**5)
    assert rows_for_detection(0.01) == 299
    assert rows_for_detection(0) is None
    assert rows_for_detection(1.0) == 1


def test_true_gap():
    assert true_gap({"a": 100, "b": 110, "c": 150}) == pytest.approx(0.10)
    assert true_gap({"a": 100}) is None


def seed_row(**overrides):
    row = {
        "true_gap": 0.20,
        "non_oracle": False,
        "zero_pass": False,
        "max_selectivity_error": 0.05,
        "cost_estimate_error": 0.01,
        "combined_allowed": True,
        "oracle_plan": "combined:a,b",
    }
    row.update(overrides)
    return row


def test_cause_tagging():
    assert tag_causes(seed_row(non_oracle=True, true_gap=0.03)) == ["near_tie"]
    # A near-tie does not explain a bad prediction when the pick was right.
    assert tag_causes(seed_row(true_gap=0.03)) == ["unexplained"]
    assert tag_causes(seed_row(zero_pass=True, max_selectivity_error=0.2)) == [
        "zero_pass",
        "selectivity_error",
    ]
    assert tag_causes(seed_row(non_oracle=True, combined_allowed=False)) == [
        "guard_rejected"
    ]
    # The guard only explains a miss when the blocked combined plan was the oracle.
    assert tag_causes(
        seed_row(non_oracle=True, combined_allowed=False, oracle_plan="sequential:a,b")
    ) == ["unexplained"]
    assert conditions(seed_row(cost_estimate_error=0.3))["cost_noise"] is True


# Command


def test_failure_analysis_cli(tmp_path, monkeypatch):
    monkeypatch.chdir(ROOT)
    out = tmp_path / "fa"
    main(
        [
            "--reports",
            str(MOVIE),
            "--settings",
            "cheap-g5-k20",
            "--tolerances",
            "0",
            "0.05",
            "--output-dir",
            str(out),
        ]
    )
    names = {p.name for p in out.iterdir()}
    assert {
        "analysis.md",
        "q1_plan_gap.csv",
        "q2_seeds.csv",
        "q2_conditions.csv",
        "q3_combining.csv",
        "tie_tolerance.csv",
        "manifest.json",
    } <= names
    manifest = json.loads((out / "manifest.json").read_text())
    assert manifest["api_calls_made"] == 0
    with (out / "q2_seeds.csv").open() as fh:
        seeds = list(csv.DictReader(fh))
    assert len(seeds) == 20
    # Matches Milestone 6: 95% oracle picks on Movie (cheap, g5, k20).
    assert sum(r["non_oracle"] == "False" for r in seeds) == 19
    with (out / "q3_combining.csv").open() as fh:
        q3 = list(csv.DictReader(fh))
    assert q3[0]["and_flips"] == "0"
    with pytest.raises(SystemExit):
        main(["--reports", str(MOVIE), "--output-dir", str(out)])
