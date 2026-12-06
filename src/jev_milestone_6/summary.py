"""Cross-dataset summary of `jev-benchmark` replays: one table for the report.

Reads benchmark output directories (each has `manifest.json`, `summary.json`
and `optimizer_runs.csv`). Baseline plans are identical across objectives, so
they are reported once per dataset and query, with every metric: calls, input
tokens, USD, runtime and quality. The optimizer is reported once per objective
for one chosen setting (default: cheap mode, g = 5, k = 20). No API calls.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import statistics
from collections.abc import Sequence
from datetime import UTC, datetime
from pathlib import Path

from jev_milestone_1.common import digest_file

DEFAULT_SETTING = "cheap-g5-k20"
STRATEGIES = (
    ("always_combined", "Always-combined"),
    ("best_fixed_order", "Best fixed order"),
    ("worst_fixed_order", "Worst fixed order"),
    ("always_separate", "Always-separate"),
)
BASELINE_COLUMNS = (
    "dataset",
    "query",
    "gold_positives",
    "strategy",
    "plan",
    "is_oracle_tokens",
    "calls",
    "input_tokens",
    "usd",
    "runtime_s",
    "precision",
    "recall",
    "f1",
)
OPTIMIZER_COLUMNS = (
    "dataset",
    "query",
    "objective",
    "setting",
    "oracle_plan",
    "picked_oracle_plan",
    "mean_plan_regret",
    "mean_calls",
    "mean_total_cost",
    "ratio_vs_always_combined",
    "ratio_vs_best_fixed_order",
    "ratio_vs_worst_fixed_order",
    "ratio_vs_always_separate",
    "mean_relative_prediction_error",
    "mean_f1",
    "mean_agreement_with_independent",
    "break_even_rows_vs_always_combined",
    "break_even_rows_vs_always_separate",
)


def load_report(directory: Path) -> dict:
    manifest = json.loads((directory / "manifest.json").read_text(encoding="utf-8"))
    summary = json.loads((directory / "summary.json").read_text(encoding="utf-8"))
    with (directory / "optimizer_runs.csv").open(encoding="utf-8", newline="") as fh:
        runs = list(csv.DictReader(fh))
    return {"dir": directory, "manifest": manifest, "summary": summary, "runs": runs}


def _finite(value):
    if isinstance(value, float) and math.isinf(value):
        return None
    return value


def _setting_parts(setting: str) -> dict:
    parts = setting.split("-")
    out = {"mode": parts[0], "k": int(parts[-1][1:])}
    out["guard_rows"] = int(parts[1][1:]) if len(parts) == 3 else out["k"]
    return out


def baseline_rows(report: dict, setting: str) -> list[dict]:
    dataset = report["manifest"]["dataset"]
    rows = []
    for qname, q in report["summary"]["queries"].items():
        opt = q["optimizer"].get(setting)
        if opt is None:
            raise ValueError(
                f"{report['dir']}: query {qname!r} has no setting {setting}"
            )
        refs = opt["summary"]["reference_plans"]
        oracle = opt["summary"]["oracle_plan"]
        for key, label in STRATEGIES:
            plan = refs[key]
            base = q["baselines"][plan]
            totals, quality = base["totals"], base["quality"]
            rows.append(
                {
                    "dataset": dataset,
                    "query": qname,
                    "gold_positives": q["gold_positives"],
                    "strategy": label,
                    "plan": plan,
                    "is_oracle_tokens": None,
                    "calls": totals["calls"],
                    "input_tokens": totals["input_tokens"],
                    "usd": totals.get("usd"),
                    "runtime_s": totals.get("latency"),
                    "precision": quality.get("precision"),
                    "recall": quality.get("recall"),
                    "f1": quality.get("f1"),
                    "_oracle": oracle,
                }
            )
    return rows


def optimizer_rows(report: dict, setting: str) -> list[dict]:
    dataset = report["manifest"]["dataset"]
    objective = report["manifest"]["objective"]
    parts = _setting_parts(setting)
    rows = []
    for qname, q in report["summary"]["queries"].items():
        opt = q["optimizer"][setting]
        agg, proj = opt["summary"], opt["projection"]
        calls = [
            float(r["total_calls"])
            for r in report["runs"]
            if r["query"] == qname
            and r["mode"] == parts["mode"]
            and int(r["k"]) == parts["k"]
            and int(r["guard_rows"]) == parts["guard_rows"]
        ]
        rows.append(
            {
                "dataset": dataset,
                "query": qname,
                "objective": objective,
                "setting": setting,
                "oracle_plan": agg["oracle_plan"],
                "picked_oracle_plan": agg["picked_oracle_plan"],
                "mean_plan_regret": agg["plan_regret"]["mean"],
                "mean_calls": statistics.fmean(calls) if calls else None,
                "mean_total_cost": agg["total_cost"]["mean"],
                "ratio_vs_always_combined": agg["ratio_vs_always_combined"]["mean"],
                "ratio_vs_best_fixed_order": agg["ratio_vs_best_fixed_order"]["mean"],
                "ratio_vs_worst_fixed_order": agg["ratio_vs_worst_fixed_order"]["mean"],
                "ratio_vs_always_separate": agg["ratio_vs_always_separate"]["mean"],
                "mean_relative_prediction_error": agg["relative_prediction_error"][
                    "mean"
                ],
                "mean_f1": agg["f1"]["mean"],
                "mean_agreement_with_independent": agg[
                    "agreement_with_independent_answers"
                ]["mean"],
                "break_even_rows_vs_always_combined": _finite(
                    proj.get("break_even_rows_vs_always_combined")
                ),
                "break_even_rows_vs_always_separate": _finite(
                    proj.get("break_even_rows_vs_always_separate")
                ),
            }
        )
    return rows


HANDOFF_COLUMNS = (
    "objective",
    "dataset",
    "query",
    "seed",
    "chosen",
    "oracle_plan",
    "prediction_error",
)


def handoff_rows(report: dict, setting: str, error_limit: float = 0.10) -> list[dict]:
    """Seeds where the optimizer chose a non-oracle plan or mispredicted by > limit."""
    parts = _setting_parts(setting)
    queries = report["summary"]["queries"]
    rows = []
    for run in report["runs"]:
        if (
            run["mode"] != parts["mode"]
            or int(run["k"]) != parts["k"]
            or int(run["guard_rows"]) != parts["guard_rows"]
        ):
            continue
        oracle = queries[run["query"]]["optimizer"][setting]["summary"]["oracle_plan"]
        predicted, actual = (
            float(run["predicted_cost_per_row"]),
            float(run["actual_cost_per_row"]),
        )
        error = predicted / actual - 1 if actual else None
        if run["chosen"] != oracle or (error is not None and abs(error) > error_limit):
            rows.append(
                {
                    "objective": report["manifest"]["objective"],
                    "dataset": run["dataset"],
                    "query": run["query"],
                    "seed": int(run["seed"]),
                    "chosen": run["chosen"],
                    "oracle_plan": oracle,
                    "prediction_error": error,
                }
            )
    return rows


def build_summary(reports: list[dict], setting: str) -> dict:
    """Baselines once per dataset/query (token view preferred); optimizer per report.

    Best and worst fixed orders are chosen per objective, so the input-token
    report defines them when one exists for that dataset.
    """
    baselines: dict[tuple, dict] = {}
    token_first = sorted(
        reports, key=lambda r: r["manifest"]["objective"] != "input_tokens"
    )
    for report in token_first:
        is_tokens = report["manifest"]["objective"] == "input_tokens"
        for row in baseline_rows(report, setting):
            oracle = row.pop("_oracle")
            row["is_oracle_tokens"] = row["plan"] == oracle if is_tokens else None
            baselines.setdefault((row["dataset"], row["query"], row["strategy"]), row)
    optimizer = [row for report in reports for row in optimizer_rows(report, setting)]
    handoff = [row for report in reports for row in handoff_rows(report, setting)]
    return {
        "baselines": list(baselines.values()),
        "optimizer": optimizer,
        "handoff": handoff,
    }


def _fmt(value, kind: str = "num") -> str:
    if value is None:
        return "n/a"
    if kind == "pct":
        return f"{(value - 1) * 100:+.1f}%"
    if kind == "rate":
        return f"{value * 100:.0f}%"
    if kind == "f1":
        return f"{value:.3f}"
    if kind == "usd":
        return f"${value:.5f}"
    if kind == "s":
        return f"{value:,.1f}"
    return f"{value:,.0f}"


def _fmt_error(value: float | None) -> str:
    return "n/a" if value is None else f"{value * 100:+.1f}%"


def to_markdown(summary: dict, setting: str) -> str:
    lines = ["# Cross-dataset summary", ""]
    lines += [
        "Baseline plans over all rows. Best and worst fixed orders are by input",
        "tokens. Runtime is the sum of recorded per-call latencies (serial",
        "execution); it drifts about ±15% between runs, while token counts are exact.",
        "",
    ]
    queries: dict[tuple, list[dict]] = {}
    for row in summary["baselines"]:
        queries.setdefault((row["dataset"], row["query"]), []).append(row)
    lines += [
        "| Dataset | Query | Gold + | Strategy | Calls | Input tokens | USD | Runtime (s) | F1 |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for (dataset, query), rows in queries.items():
        for row in rows:
            name = row["strategy"] + (" ★" if row["is_oracle_tokens"] else "")
            lines.append(
                f"| {dataset} | {query} | {row['gold_positives']} | {name} | "
                f"{_fmt(row['calls'])} | {_fmt(row['input_tokens'])} | "
                f"{_fmt(row['usd'], 'usd')} | {_fmt(row['runtime_s'], 's')} | "
                f"{_fmt(row['f1'], 'f1')} |"
            )
    lines += [
        "",
        "★ = cheapest plan by input tokens (the oracle).",
        "",
        f"## Optimizer ({setting}), mean over seeds",
        "",
        "| Dataset | Query | Objective | Picked oracle | vs always-combined | vs best order | "
        "vs worst order | vs always-separate | Prediction error | Mean calls | F1 |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for row in summary["optimizer"]:
        lines.append(
            f"| {row['dataset']} | {row['query']} | {row['objective']} | "
            f"{_fmt(row['picked_oracle_plan'], 'rate')} | "
            f"{_fmt(row['ratio_vs_always_combined'], 'pct')} | "
            f"{_fmt(row['ratio_vs_best_fixed_order'], 'pct')} | "
            f"{_fmt(row['ratio_vs_worst_fixed_order'], 'pct')} | "
            f"{_fmt(row['ratio_vs_always_separate'], 'pct')} | "
            f"{_fmt_error(row['mean_relative_prediction_error'])} | "
            f"{_fmt(row['mean_calls'])} | {_fmt(row['mean_f1'], 'f1')} |"
        )
    return "\n".join(lines) + "\n"


def _write_csv(path: Path, columns: Sequence[str], rows: list[dict]) -> None:
    with path.open("x", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(columns), extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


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
        "--setting",
        default=DEFAULT_SETTING,
        help="Optimizer setting key, e.g. cheap-g5-k20 or full-k20",
    )
    parser.add_argument(
        "--output-dir", type=Path, default=Path("results/milestone6/summary")
    )
    args = parser.parse_args(argv)
    if args.output_dir.exists():
        parser.error(f"Output directory already exists: {args.output_dir}")
    try:
        reports = [load_report(d) for d in args.reports]
        summary = build_summary(reports, args.setting)
    except (OSError, ValueError, KeyError) as error:
        parser.error(str(error))
    out = args.output_dir
    out.mkdir(parents=True)
    _write_csv(out / "baselines.csv", BASELINE_COLUMNS, summary["baselines"])
    _write_csv(out / "optimizer.csv", OPTIMIZER_COLUMNS, summary["optimizer"])
    _write_csv(out / "milestone7_handoff.csv", HANDOFF_COLUMNS, summary["handoff"])
    (out / "summary.md").write_text(
        to_markdown(summary, args.setting), encoding="utf-8"
    )
    with (out / "manifest.json").open("x", encoding="utf-8") as fh:
        json.dump(
            {
                "created_at": datetime.now(UTC).isoformat(),
                "setting": args.setting,
                "reports": {
                    str(d): digest_file(d / "summary.json") for d in args.reports
                },
                "api_calls_made": 0,
            },
            fh,
            indent=2,
            sort_keys=True,
        )
        fh.write("\n")
    print((out / "summary.md").read_text(encoding="utf-8"))
    print(f"Saved summary to {out}")


if __name__ == "__main__":
    main()
