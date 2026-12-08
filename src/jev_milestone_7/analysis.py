"""Milestone 7 failure analysis: when the optimizer is right, where estimates fail,
and whether combining questions changes Jev's answers. Plus a tie-tolerance sweep.

Offline only: rebuilds each `jev-benchmark` replay from its manifest (same input,
calls, pricing, threshold and queries) and re-simulates seeds. No API calls, no
SDK import, no credentials.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import statistics
import sys
from collections import Counter, defaultdict
from collections.abc import Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from jev_milestone_1.common import digest_file, read_jsonl
from jev_milestone_2.experiment import Plan, Pricing
from jev_milestone_3.sampling import draw_sample, safe_binary_metrics
from jev_milestone_5.collect import parse_query
from jev_milestone_5.replay import (
    CallStore,
    baselines,
    query_key,
    run_plan,
    simulate_optimizer,
    totals,
)

DEFAULT_SETTINGS = ("cheap-g5-k20", "full-k20")
DEFAULT_TOLERANCES = (0.0, 0.02, 0.05, 0.10)
NEAR_TIE = 0.05
LARGE_ERROR = 0.10
GUARD_ROWS = (5, 10, 20)
GROUP_FIELDS = ("diagnosis", "component_class")


# ---------------------------------------------------------------------------
# Small pure helpers (unit-tested)


def mcnemar_exact(b: int, c: int) -> float:
    """Two-sided exact McNemar p-value from the discordant counts b and c."""
    n = b + c
    if n == 0:
        return 1.0
    tail = sum(math.comb(n, i) for i in range(min(b, c) + 1)) / 2**n
    return min(1.0, 2 * tail)


def detection_probability(p: float, rows: int) -> float:
    """Chance a `rows`-row guard sees at least one disagreement at per-row rate p."""
    return 1 - (1 - p) ** rows


def rows_for_detection(p: float, target: float = 0.95) -> int | None:
    """Rows a guard needs to see a disagreement with probability `target`."""
    if p <= 0:
        return None
    if p >= 1:
        return 1
    return math.ceil(math.log(1 - target) / math.log(1 - p))


def true_gap(plan_costs: dict[str, float]) -> float | None:
    """Second-best / best per-row cost - 1 over the candidate plans."""
    values = sorted(v for v in plan_costs.values() if v is not None)
    if len(values) < 2 or values[0] <= 0:
        return None
    return values[1] / values[0] - 1


CONDITIONS = (
    "near_tie",
    "zero_pass",
    "selectivity_error",
    "cost_noise",
    "guard_rejected",
)
CAUSES = (
    "near_tie",
    "zero_pass",
    "selectivity_error",
    "cost_noise",
    "guard_rejected",
    "unexplained",
)


def conditions(row: dict) -> dict[str, bool]:
    """Conditions that can make a seed fail; measured on every seed, failing or not."""
    return {
        "near_tie": row["true_gap"] is not None and row["true_gap"] < NEAR_TIE,
        "zero_pass": bool(row["zero_pass"]),
        "selectivity_error": row["max_selectivity_error"] is not None
        and row["max_selectivity_error"] > LARGE_ERROR,
        "cost_noise": row["cost_estimate_error"] is not None
        and row["cost_estimate_error"] > LARGE_ERROR,
        "guard_rejected": not row["combined_allowed"],
    }


def tag_causes(row: dict) -> list[str]:
    """Why a failing seed failed (several tags allowed).

    near_tie and guard_rejected only explain a wrong pick (not a bad prediction);
    guard_rejected only when the oracle was the combined plan the guard blocked.
    """
    present = conditions(row)
    causes = [c for c in ("zero_pass", "selectivity_error", "cost_noise") if present[c]]
    if row["non_oracle"] and present["near_tie"]:
        causes.insert(0, "near_tie")
    if (
        row["non_oracle"]
        and present["guard_rejected"]
        and row["oracle_plan"].startswith("combined:")
    ):
        causes.append("guard_rejected")
    return causes or ["unexplained"]


def _setting(key: str) -> dict:
    parts = key.split("-")
    k = int(parts[-1][1:])
    return {
        "mode": parts[0],
        "k": k,
        "guard_rows": int(parts[1][1:]) if len(parts) == 3 else k,
    }


def _mean(values: list[float | None]) -> float | None:
    values = [v for v in values if v is not None]
    return statistics.fmean(values) if values else None


def _rel(a: float | None, b: float | None) -> float | None:
    return None if a is None or not b else a / b - 1


# ---------------------------------------------------------------------------
# Loading


def load_replay(directory: Path) -> dict:
    """Rebuild a replay's call store, records and gold labels from its manifest."""
    manifest = json.loads((directory / "manifest.json").read_text(encoding="utf-8"))
    summary = json.loads((directory / "summary.json").read_text(encoding="utf-8"))
    pricing = Pricing(**manifest["pricing"]) if manifest.get("pricing") else None
    store = CallStore(threshold=manifest["threshold"])
    for path in manifest["calls_files"]:
        for call in read_jsonl(Path(path)):
            store.add(call, pricing)
    records = read_jsonl(Path(manifest["input_file"]))
    return {
        "dir": directory,
        "manifest": manifest,
        "summary": summary,
        "dataset": manifest["dataset"],
        "objective": manifest["objective"],
        "store": store,
        "records": records,
        "ids": [r["id"] for r in records],
        "queries": [parse_query(q) for q in manifest["queries"]],
    }


class Costs:
    """Per-row cost of every candidate plan, for actual costs on any row subset."""

    def __init__(
        self, store: CallStore, filters: tuple[str, ...], ids: list[str], objective: str
    ):
        from jev_milestone_5.replay import candidate_plans

        self.per_row: dict[str, dict[str, float]] = {}
        for plan in candidate_plans(filters):
            self.per_row[plan.name] = {
                i: totals(run_plan(store, plan, [i]).calls)[objective] for i in ids
            }

    def mean(self, plan: str, ids: list[str]) -> float:
        return statistics.fmean(self.per_row[plan][i] for i in ids)


# ---------------------------------------------------------------------------
# Q1: plan gap vs correctness


def q1_rows(replay: dict) -> list[dict]:
    rows = []
    objective = replay["objective"]
    for q in replay["queries"]:
        qname = " AND ".join(q)
        report = replay["summary"]["queries"][qname]
        plan_costs = {
            name: b["per_row"][objective]
            for name, b in report["baselines"].items()
            if b["strategy"] != "independent"
        }
        gap = true_gap(plan_costs)
        for setting, opt in report["optimizer"].items():
            agg = opt["summary"]
            rows.append(
                {
                    "dataset": replay["dataset"],
                    "query": qname,
                    "n_filters": len(q),
                    "objective": objective,
                    "setting": setting,
                    "oracle_plan": agg["oracle_plan"],
                    "true_gap": gap,
                    "picked_oracle_plan": agg["picked_oracle_plan"],
                    "mean_regret": agg["plan_regret"]["mean"],
                    "max_regret": agg["plan_regret"]["max"],
                }
            )
    return rows


# ---------------------------------------------------------------------------
# Q2: estimate failures, and the tie-tolerance sweep (both re-simulate seeds)


def _full_pass_rates(
    store: CallStore, filters: tuple[str, ...], ids: list[str], source: str
) -> dict:
    if source == "combined":
        calls = [store.combined[(i, query_key(filters))] for i in ids]
        return {
            f: statistics.fmean(store.decision(c, f) for c in calls) for f in filters
        }
    return {
        f: statistics.fmean(store.decision(store.single[(i, f)], f) for i in ids)
        for f in filters
    }


def _full_call_costs(
    store: CallStore, filters: tuple[str, ...], ids: list[str], objective: str
) -> dict:
    field = {
        "usd": "estimated_cost_usd",
        "input_tokens": "input_tokens",
        "latency": "latency_seconds",
    }[objective]
    out = {
        "combined": statistics.fmean(
            store.combined[(i, query_key(filters))][field] for i in ids
        )
    }
    for f in filters:
        out[f] = statistics.fmean(store.single[(i, f)][field] for i in ids)
    return out


def simulate_query(
    replay: dict,
    filters: tuple[str, ...],
    settings: Sequence[str],
    tolerances: Sequence[float],
) -> tuple[list[dict], list[dict]]:
    """Per-seed estimate diagnostics (Q2) and the tie-tolerance sweep for one query."""
    store, records, ids = replay["store"], replay["records"], replay["ids"]
    objective = replay["objective"]
    manifest = replay["manifest"]
    qname = " AND ".join(filters)
    gold = {r["id"]: int(all(r["gold"][f] for f in filters)) for r in records}
    base = baselines(store, filters, ids, gold)
    plan_costs = {
        n: b["per_row"][objective]
        for n, b in base.items()
        if b["strategy"] != "independent"
    }
    oracle = min(plan_costs, key=plan_costs.get)
    combined_name = Plan("combined", filters).name
    gap = true_gap(plan_costs)
    costs = Costs(store, filters, ids, objective)
    rates = {
        s: _full_pass_rates(store, filters, ids, s) for s in ("combined", "single")
    }
    call_costs = _full_call_costs(store, filters, ids, objective)
    common = {"dataset": replay["dataset"], "query": qname, "objective": objective}

    q2, sweep = [], []
    for setting in settings:
        st = _setting(setting)
        for seed in manifest["seeds"]:
            run = simulate_optimizer(
                store,
                filters,
                records,
                gold,
                k=st["k"],
                seed=seed,
                mode=st["mode"],
                guard_rows=st["guard_rows"],
                objective=objective,
                agreement_threshold=manifest["agreement_threshold"],
            )
            sample_ids = {r["id"] for r in draw_sample(records, st["k"], seed)}
            rest = [i for i in ids if i not in sample_ids]
            errors = {}
            for c in run["choice"]["candidates"]:
                if c["predicted_cost_per_row"] is not None:
                    errors[c["plan"]] = _rel(
                        c["predicted_cost_per_row"], costs.mean(c["plan"], rest)
                    )
            est = run["estimates"]
            source = "combined" if st["mode"] == "cheap" else "single"
            sel_err = max(
                abs(est["per_filter"][f]["selectivity"] - rates[source][f])
                for f in filters
            )
            zero = any(
                est["per_filter"][f]["passes"] == 0 and rates[source][f] > 0
                for f in filters
            )
            cost_errs = [
                _rel(est["combined"]["mean_cost"][objective], call_costs["combined"])
            ]
            if st["mode"] == "full":
                cost_errs += [
                    _rel(est["per_filter"][f]["mean_cost"][objective], call_costs[f])
                    for f in filters
                ]
            cost_err = max((abs(e) for e in cost_errs if e is not None), default=None)
            chosen_err = errors.get(run["chosen"])
            row = {
                **common,
                "setting": setting,
                "seed": seed,
                "chosen": run["chosen"],
                "oracle_plan": oracle,
                "true_gap": gap,
                "non_oracle": run["chosen"] != oracle,
                "regret": plan_costs[run["chosen"]] / plan_costs[oracle] - 1,
                "chosen_prediction_error": chosen_err,
                "oracle_prediction_error": errors.get(oracle),
                "mean_candidate_prediction_error": _mean(list(errors.values())),
                "max_selectivity_error": sel_err,
                "zero_pass": zero,
                "cost_estimate_error": cost_err,
                "combined_allowed": run["combined_allowed"],
            }
            row["failure"] = row["non_oracle"] or (
                chosen_err is not None and abs(chosen_err) > LARGE_ERROR
            )
            row["causes"] = ";".join(tag_causes(row)) if row["failure"] else ""
            q2.append(row)

    # Tie tolerance: cheap k20 g5 (the recommended setting) by default.
    st = _setting(settings[0])
    combined_total = base[combined_name]["totals"][objective]
    oracle_total = base[oracle]["totals"][objective]
    for tol in tolerances:
        runs = [
            simulate_optimizer(
                store,
                filters,
                records,
                gold,
                k=st["k"],
                seed=seed,
                mode=st["mode"],
                guard_rows=st["guard_rows"],
                objective=objective,
                agreement_threshold=manifest["agreement_threshold"],
                tie_tolerance=tol,
            )
            for seed in manifest["seeds"]
        ]
        regrets = [plan_costs[r["chosen"]] / plan_costs[oracle] - 1 for r in runs]
        sweep.append(
            {
                **common,
                "setting": settings[0],
                "tie_tolerance": tol,
                "oracle_plan": oracle,
                "true_gap": gap,
                "picked_oracle_plan": statistics.fmean(
                    r["chosen"] == oracle for r in runs
                ),
                "picked_combined": statistics.fmean(
                    r["chosen"] == combined_name for r in runs
                ),
                "mean_regret": statistics.fmean(regrets),
                "max_regret": max(regrets),
                "ratio_vs_always_combined": statistics.fmean(
                    r["total"][objective] for r in runs
                )
                / combined_total,
                "ratio_vs_oracle": statistics.fmean(r["total"][objective] for r in runs)
                / oracle_total,
            }
        )
    return q2, sweep


def summarize_q2(rows: list[dict]) -> list[dict]:
    groups: dict[tuple, list[dict]] = defaultdict(list)
    for r in rows:
        groups[(r["dataset"], r["query"], r["objective"], r["setting"])].append(r)
    out = []
    for (dataset, query, objective, setting), rs in groups.items():
        causes = Counter(c for r in rs if r["failure"] for c in r["causes"].split(";"))
        chosen = _mean([r["chosen_prediction_error"] for r in rs])
        candidates = _mean([r["mean_candidate_prediction_error"] for r in rs])
        out.append(
            {
                "dataset": dataset,
                "query": query,
                "objective": objective,
                "setting": setting,
                "seeds": len(rs),
                "true_gap": rs[0]["true_gap"],
                "picked_oracle_plan": statistics.fmean(not r["non_oracle"] for r in rs),
                "mean_chosen_prediction_error": chosen,
                "mean_oracle_prediction_error": _mean(
                    [r["oracle_prediction_error"] for r in rs]
                ),
                "mean_candidate_prediction_error": candidates,
                "optimizers_curse": None
                if chosen is None or candidates is None
                else chosen - candidates,
                "mean_max_selectivity_error": _mean(
                    [r["max_selectivity_error"] for r in rs]
                ),
                "zero_pass_fraction": statistics.fmean(r["zero_pass"] for r in rs),
                "mean_cost_estimate_error": _mean(
                    [r["cost_estimate_error"] for r in rs]
                ),
                "failures": sum(r["failure"] for r in rs),
                "guard_rejected_fraction": statistics.fmean(
                    not r["combined_allowed"] for r in rs
                ),
                **{f"cause_{c}": causes.get(c, 0) for c in CAUSES},
            }
        )
    return out


# ---------------------------------------------------------------------------
# Q3: does combining change answers?


def q3_rows(replay: dict) -> tuple[list[dict], list[dict]]:
    store, records = replay["store"], replay["records"]
    by_id = {r["id"]: r for r in records}
    rows, groups = [], []
    for filters in replay["queries"]:
        ids = replay["ids"]
        comb = {i: store.combined[(i, query_key(filters))] for i in ids}
        sep = {(i, f): store.single[(i, f)] for i in ids for f in filters}
        dc = {i: {f: store.decision(comb[i], f) for f in filters} for i in ids}
        ds = {i: {f: store.decision(sep[(i, f)], f) for f in filters} for i in ids}
        and_c = {i: int(all(dc[i].values())) for i in ids}
        and_s = {i: int(all(ds[i].values())) for i in ids}
        b = sum(and_c[i] and not and_s[i] for i in ids)
        c = sum(and_s[i] and not and_c[i] for i in ids)
        n = len(ids)
        gold_and = [int(all(by_id[i]["gold"][f] for f in filters)) for i in ids]
        f1_c = safe_binary_metrics(gold_and, [and_c[i] for i in ids])["f1"]
        f1_s = safe_binary_metrics(gold_and, [and_s[i] for i in ids])["f1"]
        any_flip = [i for i in ids if dc[i] != ds[i]]
        # Distance of the separate call's probability from the threshold, for
        # every per-filter decision and for the ones combining flipped.
        margins = [
            abs(sep[(i, f)]["probabilities"][f] - store.threshold)
            for i in ids
            for f in filters
        ]
        flip_margins = [
            abs(sep[(i, f)]["probabilities"][f] - store.threshold)
            for i in ids
            for f in filters
            if dc[i][f] != ds[i][f]
        ]
        p_and = (b + c) / n
        row = {
            "dataset": replay["dataset"],
            "query": " AND ".join(filters),
            "n_filters": len(filters),
            "rows": n,
            "and_flips": b + c,
            "and_flip_rate": p_and,
            "combined_yes_separate_no": b,
            "combined_no_separate_yes": c,
            "mcnemar_p": mcnemar_exact(b, c),
            "rows_with_any_filter_flip": len(any_flip),
            "f1_combined": f1_c,
            "f1_separate": f1_s,
            "f1_difference": None if f1_c is None or f1_s is None else f1_c - f1_s,
            "filter_flips": len(flip_margins),
            "flip_max_distance_from_threshold": max(flip_margins)
            if flip_margins
            else None,
            "share_decisions_within_0.1_of_threshold": statistics.fmean(
                m < 0.1 for m in margins
            ),
            "guard_rows_for_95pct": rows_for_detection(p_and),
            **{
                f"guard_detect_g{g}": detection_probability(p_and, g)
                for g in GUARD_ROWS
            },
        }
        for f in filters:
            fb = sum(dc[i][f] and not ds[i][f] for i in ids)
            fc = sum(ds[i][f] and not dc[i][f] for i in ids)
            gold_f = [by_id[i]["gold"][f] for i in ids]
            row[f"{f}:flips"] = fb + fc
            row[f"{f}:combined_yes_separate_no"] = fb
            row[f"{f}:mcnemar_p"] = mcnemar_exact(fb, fc)
            row[f"{f}:mean_probability_shift"] = statistics.fmean(
                comb[i]["probabilities"][f] - sep[(i, f)]["probabilities"][f]
                for i in ids
            )
            row[f"{f}:f1_combined"] = safe_binary_metrics(
                gold_f, [dc[i][f] for i in ids]
            )["f1"]
            row[f"{f}:f1_separate"] = safe_binary_metrics(
                gold_f, [ds[i][f] for i in ids]
            )["f1"]
        rows.append(row)
        for field in GROUP_FIELDS:
            if field not in records[0]:
                continue
            counts = Counter(by_id[i][field] for i in ids)
            flips = Counter(by_id[i][field] for i in any_flip)
            for value, total in sorted(counts.items()):
                if flips.get(value):
                    groups.append(
                        {
                            "dataset": replay["dataset"],
                            "query": " AND ".join(filters),
                            "field": field,
                            "value": value,
                            "rows": total,
                            "rows_with_any_filter_flip": flips[value],
                        }
                    )
    return rows, groups


# ---------------------------------------------------------------------------
# Report


def _pct(v, signed=True, digits=1):
    if v is None:
        return "n/a"
    return f"{v * 100:+.{digits}f}%" if signed else f"{v * 100:.{digits}f}%"


def _group(rows: list[dict], keys: tuple[str, ...]) -> dict[tuple, list[dict]]:
    out: dict[tuple, list[dict]] = defaultdict(list)
    for r in rows:
        out[tuple(r[k] for k in keys)].append(r)
    return dict(out)


def condition_lift(seeds: list[dict]) -> list[dict]:
    """Failure rate with vs without each condition, per objective."""
    out = []
    for (objective,), rs in sorted(_group(seeds, ("objective",)).items()):
        for c in CONDITIONS:
            with_c = [r for r in rs if conditions(r)[c]]
            without = [r for r in rs if not conditions(r)[c]]
            out.append(
                {
                    "objective": objective,
                    "condition": c,
                    "seeds_with": len(with_c),
                    "failure_rate_with": statistics.fmean(r["failure"] for r in with_c)
                    if with_c
                    else None,
                    "failure_rate_without": statistics.fmean(
                        r["failure"] for r in without
                    )
                    if without
                    else None,
                    "tagged": sum(
                        c in r["causes"].split(";") for r in rs if r["failure"]
                    ),
                }
            )
    return out


def _f1(v: float | None) -> str:
    return "n/a" if v is None else f"{v:.3f}"


def gap_buckets(q1: list[dict]) -> list[dict]:
    edges = [
        (0, 0.02, "< 2%"),
        (0.02, 0.05, "2–5%"),
        (0.05, 0.10, "5–10%"),
        (0.10, math.inf, "≥ 10%"),
    ]
    out = []
    for objective in sorted({r["objective"] for r in q1}):
        for lo, hi, label in edges:
            rs = [
                r
                for r in q1
                if r["objective"] == objective
                and r["true_gap"] is not None
                and lo <= r["true_gap"] < hi
            ]
            if rs:
                out.append(
                    {
                        "objective": objective,
                        "gap": label,
                        "cells": len(rs),
                        "queries": len(
                            {(r["dataset"], r["query"], r["objective"]) for r in rs}
                        ),
                        "mean_pick_rate": statistics.fmean(
                            r["picked_oracle_plan"] for r in rs
                        ),
                        "mean_regret": statistics.fmean(r["mean_regret"] for r in rs),
                        "worst_regret": max(r["max_regret"] for r in rs),
                    }
                )
    return out


def to_markdown(result: dict, settings: Sequence[str]) -> str:
    L = [
        "# Milestone 7 failure analysis",
        "",
        "Generated by `jev-failure-analysis` (0 API calls).",
        "",
    ]
    L += [
        "## Q1. Correct plan vs. true gap between the two best plans",
        "",
        "One cell = dataset × query × objective × optimizer setting (20 seeds).",
        "",
        "| Objective | True gap | Cells | Queries | Mean pick rate | Mean regret | Worst regret |",
        "|---|---|---|---|---|---|---|",
    ]
    for b in result["gap_buckets"]:
        L.append(
            f"| {b['objective']} | {b['gap']} | {b['cells']} | {b['queries']} | {_pct(b['mean_pick_rate'], False, 0)} | "
            f"{_pct(b['mean_regret'])} | {_pct(b['worst_regret'])} |"
        )
    best_by_query: dict[tuple, dict] = {}
    for r in result["q1"]:
        key = (r["dataset"], r["query"], r["objective"])
        if (
            key not in best_by_query
            or r["max_regret"] > best_by_query[key]["max_regret"]
        ):
            best_by_query[key] = r
    worst = sorted(best_by_query.values(), key=lambda r: -r["max_regret"])[:6]
    L += [
        "",
        "Largest single-seed regret per query (worst setting):",
        "",
        "| Dataset | Query | Objective | Setting | True gap | Max regret |",
        "|---|---|---|---|---|---|",
    ]
    for r in worst:
        L.append(
            f"| {r['dataset']} | {r['query']} | {r['objective']} | {r['setting']} | {_pct(r['true_gap'])} | {_pct(r['max_regret'])} |"
        )
    L += [
        "",
        f"## Q2. Estimate failures ({', '.join(settings)})",
        "",
        "| Dataset | Query | Objective | Setting | Gap | Picked oracle | Chosen-plan error | Oracle-plan error | Optimizer's curse | Max selectivity error | Zero-pass | Cost-estimate error | Failures |",
        "|---|---|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for r in result["q2_summary"]:
        L.append(
            f"| {r['dataset']} | {r['query']} | {r['objective']} | {r['setting']} | {_pct(r['true_gap'])} | "
            f"{_pct(r['picked_oracle_plan'], False, 0)} | {_pct(r['mean_chosen_prediction_error'])} | "
            f"{_pct(r['mean_oracle_prediction_error'])} | {_pct(r['optimizers_curse'])} | "
            f"{r['mean_max_selectivity_error']:.3f} | {_pct(r['zero_pass_fraction'], False, 0)} | "
            f"{_pct(r['mean_cost_estimate_error'], False)} | {r['failures']}/{r['seeds']} |"
        )
    L += [
        "",
        "How often each condition comes with a failure (non-oracle pick or |prediction",
        "error| > 10%). 'With' = failure rate among seeds where the condition holds;",
        "'without' = among the rest. Conditions are measured on every seed.",
        "",
        "| Objective | Condition | Seeds with it | Failure rate with | Failure rate without | Tagged as a cause |",
        "|---|---|---|---|---|---|",
    ]
    for row in condition_lift(result["q2_seeds"]):
        L.append(
            f"| {row['objective']} | {row['condition']} | {row['seeds_with']} | "
            f"{_pct(row['failure_rate_with'], False, 0)} | {_pct(row['failure_rate_without'], False, 0)} | "
            f"{row['tagged']} |"
        )
    L += [
        "",
        "## Q3. Combined vs. separate answers",
        "",
        "| Dataset | Query | AND flips | Combined yes / separate yes only | McNemar p | F1 combined | F1 separate | Guard detects (g=5) | Rows for 95% |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for r in result["q3"]:
        L.append(
            f"| {r['dataset']} | {r['query']} | {r['and_flips']}/{r['rows']} ({_pct(r['and_flip_rate'], False, 2)}) | "
            f"{r['combined_yes_separate_no']} / {r['combined_no_separate_yes']} | {r['mcnemar_p']:.3f} | "
            f"{_f1(r['f1_combined'])} | {_f1(r['f1_separate'])} | "
            f"{_pct(r['guard_detect_g5'], False, 1)} | {r['guard_rows_for_95pct'] or 'never'} |"
        )
    flips = sum(r["filter_flips"] for r in result["q3"])
    worst_margin = max(
        (
            r["flip_max_distance_from_threshold"]
            for r in result["q3"]
            if r["flip_max_distance_from_threshold"] is not None
        ),
        default=None,
    )
    if flips:
        L += [
            "",
            f"Across all queries, combining flipped {flips} single-filter decisions. The",
            "separate call's probability was at most "
            f"{worst_margin:.2f} away from the threshold on every one of them, while only "
            f"{_pct(statistics.fmean(r['share_decisions_within_0.1_of_threshold'] for r in result['q3']), False)} "
            "of decisions (mean over queries) are within 0.1 of it.",
        ]
    L += [
        "",
        f"## Tie tolerance ({settings[0]})",
        "",
        "| Objective | Tolerance | Mean pick rate | Mean regret | Worst regret | Mean cost vs always-combined | Mean cost vs oracle |",
        "|---|---|---|---|---|---|---|",
    ]
    for (obj, tol), rs in sorted(
        _group(result["tie_tolerance"], ("objective", "tie_tolerance")).items()
    ):
        L.append(
            f"| {obj} | {tol:.2f} | {_pct(statistics.fmean(r['picked_oracle_plan'] for r in rs), False, 0)} | "
            f"{_pct(statistics.fmean(r['mean_regret'] for r in rs))} | {_pct(max(r['max_regret'] for r in rs))} | "
            f"{_pct(statistics.fmean(r['ratio_vs_always_combined'] for r in rs) - 1)} | "
            f"{_pct(statistics.fmean(r['ratio_vs_oracle'] for r in rs) - 1)} |"
        )
    L += [
        "",
        "Input tokens, by dataset (mean over its queries) and for the one query whose",
        "oracle is sequential:",
        "",
        "| Dataset / query | t = 0 | t = 0.02 | t = 0.05 | t = 0.10 |",
        "|---|---|---|---|---|",
    ]
    tokens = [r for r in result["tie_tolerance"] if r["objective"] == "input_tokens"]
    tols = sorted({r["tie_tolerance"] for r in tokens})
    for name, rs in _group(tokens, ("dataset",)).items():
        by_tol = _group(rs, ("tie_tolerance",))
        L.append(
            f"| {name[0]}: cost vs always-combined | "
            + " | ".join(
                _pct(
                    statistics.fmean(
                        r["ratio_vs_always_combined"] for r in by_tol[(t,)]
                    )
                    - 1
                )
                for t in tols
            )
            + " |"
        )
    for r_query in sorted(
        {r["query"] for r in tokens if not r["oracle_plan"].startswith("combined:")}
    ):
        rs = {r["tie_tolerance"]: r for r in tokens if r["query"] == r_query}
        L.append(
            f"| `{r_query}` (oracle sequential): cost vs always-combined | "
            + " | ".join(_pct(rs[t]["ratio_vs_always_combined"] - 1) for t in tols)
            + " |"
        )
    return "\n".join(L) + "\n"


def _write_csv(path: Path, rows: list[dict]) -> None:
    fields: list[str] = []
    for r in rows:
        fields += [k for k in r if k not in fields]
    with path.open("x", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def run_analysis(
    replays: list[dict], settings: Sequence[str], tolerances: Sequence[float]
) -> dict:
    q1, q2, sweep, q3, groups = [], [], [], [], []
    seen_q3 = set()
    for replay in replays:
        q1 += q1_rows(replay)
        for filters in replay["queries"]:
            seeds, tie = simulate_query(replay, filters, settings, tolerances)
            q2 += seeds
            sweep += tie
        if replay["dataset"] not in seen_q3:  # answers do not depend on the objective
            seen_q3.add(replay["dataset"])
            rows, grp = q3_rows(replay)
            q3 += rows
            groups += grp
    return {
        "q1": q1,
        "gap_buckets": gap_buckets(q1),
        "q2_seeds": q2,
        "q2_summary": summarize_q2(q2),
        "q2_conditions": condition_lift(q2),
        "q3": q3,
        "q3_groups": groups,
        "tie_tolerance": sweep,
    }


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--reports",
        type=Path,
        nargs="+",
        required=True,
        help="jev-benchmark output directories",
    )
    parser.add_argument(
        "--settings",
        nargs="+",
        default=list(DEFAULT_SETTINGS),
        help="Optimizer settings to re-simulate; the first is used for the tie-tolerance sweep",
    )
    parser.add_argument(
        "--tolerances", type=float, nargs="+", default=list(DEFAULT_TOLERANCES)
    )
    parser.add_argument(
        "--output-dir", type=Path, default=Path("results/milestone7/failure-analysis")
    )
    args = parser.parse_args(argv)
    if args.output_dir.exists():
        parser.error(f"Output directory already exists: {args.output_dir}")
    if any(t < 0 for t in args.tolerances):
        parser.error("--tolerances must be >= 0")
    try:
        for s in args.settings:
            _setting(s)
        replays = [load_replay(d) for d in args.reports]
        result = run_analysis(replays, args.settings, args.tolerances)
    except (OSError, ValueError, KeyError, IndexError) as error:
        parser.error(str(error))

    out = args.output_dir
    out.mkdir(parents=True)
    files = {
        "q1_plan_gap.csv": result["q1"],
        "q1_gap_buckets.csv": result["gap_buckets"],
        "q2_seeds.csv": result["q2_seeds"],
        "q2_summary.csv": result["q2_summary"],
        "q2_conditions.csv": result["q2_conditions"],
        "q3_combining.csv": result["q3"],
        "q3_flips_by_group.csv": result["q3_groups"],
        "tie_tolerance.csv": result["tie_tolerance"],
    }
    for name, rows in files.items():
        _write_csv(out / name, rows)
    (out / "analysis.md").write_text(
        to_markdown(result, args.settings), encoding="utf-8"
    )
    with (out / "manifest.json").open("x", encoding="utf-8") as fh:
        json.dump(
            {
                "created_at": datetime.now(UTC).isoformat(),
                "reports": {
                    str(d): digest_file(d / "manifest.json") for d in args.reports
                },
                "settings": args.settings,
                "tolerances": args.tolerances,
                "near_tie_threshold": NEAR_TIE,
                "large_error_threshold": LARGE_ERROR,
                "api_calls_made": 0,
                "python": sys.version.split()[0],
                "outputs": {n: digest_file(out / n) for n in [*files, "analysis.md"]},
            },
            fh,
            indent=2,
            sort_keys=True,
        )
        fh.write("\n")
    print((out / "analysis.md").read_text(encoding="utf-8"))
    print(f"Saved failure analysis to {out}")


if __name__ == "__main__":
    main()
