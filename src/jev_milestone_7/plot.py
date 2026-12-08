"""Optional plots for the Milestone 7 failure analysis.

matplotlib is not a project dependency; run with:

    uv run --with matplotlib python -m jev_milestone_7.plot results/milestone7/failure-analysis
"""

from __future__ import annotations

import argparse
import csv
import statistics
from collections import defaultdict
from pathlib import Path

SURFACE = "#fcfcfb"
INK = "#0b0b0b"
INK_SECONDARY = "#52514e"
GRID = "#e4e3df"
# Reference categorical palette, fixed order (validated: slots 1-4 pass; 3-4 need direct labels).
SLOTS = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100"]
SERIES = {
    "input_tokens": ("Input tokens", SLOTS[0], "o"),
    "latency": ("Runtime", SLOTS[1], "s"),
}
DATASET_NAMES = {
    "sembench-movie": "Movie",
    "goemotions": "GoEmotions",
    "sembench-medical": "Medical",
    "sembench-cars": "Cars",
}


def _read(path: Path) -> list[dict]:
    with path.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def _style(plt) -> None:
    plt.rcParams.update(
        {
            "font.size": 10,
            "axes.edgecolor": GRID,
            "axes.labelcolor": INK_SECONDARY,
            "xtick.color": INK_SECONDARY,
            "ytick.color": INK_SECONDARY,
            "axes.spines.top": False,
            "axes.spines.right": False,
        }
    )


def _finish(ax, title: str, xlabel: str, ylabel: str) -> None:
    ax.set_facecolor(SURFACE)
    ax.set_title(title, color=INK, loc="left", fontsize=11)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)


def plot_gap(plt, rows: list[dict], setting: str, out: Path) -> None:
    from matplotlib.ticker import FuncFormatter, LogLocator

    rows = [r for r in rows if r["setting"] == setting and r["true_gap"]]
    fig, axes = plt.subplots(1, 2, figsize=(11, 3.8), facecolor=SURFACE)
    for objective, (label, color, marker) in SERIES.items():
        rs = [r for r in rows if r["objective"] == objective]
        x = [float(r["true_gap"]) * 100 for r in rs]
        for ax, field in zip(axes, ("picked_oracle_plan", "mean_regret")):
            ax.scatter(
                x,
                [float(r[field]) * 100 for r in rs],
                s=46,
                color=color,
                marker=marker,
                edgecolors=SURFACE,
                linewidths=1.5,
                label=label,
                zorder=3,
            )
    for ax in axes:
        ax.set_xscale("log")
        ax.xaxis.set_major_locator(LogLocator(base=10, subs=(1, 2, 5)))
        ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}%"))
        ax.axvline(5, color=GRID, linewidth=1, linestyle=":", zorder=1)
    axes[0].set_ylim(-3, 103)
    axes[0].annotate(
        "5% gap",
        (5, 2),
        xytext=(4, 0),
        textcoords="offset points",
        color=INK_SECONDARY,
        fontsize=9,
    )
    _finish(
        axes[0],
        "Picked the cheapest plan",
        "true gap between the two best plans (log scale)",
        "% of 20 seeds",
    )
    _finish(
        axes[1],
        "Mean regret (extra cost of the chosen plan)",
        "true gap between the two best plans (log scale)",
        "% above the cheapest plan",
    )
    axes[1].set_ylim(bottom=-0.5)
    axes[0].legend(frameon=False, loc="lower right", labelcolor=INK_SECONDARY)
    fig.suptitle(
        f"Optimizer correctness vs. how far apart the plans are ({setting}, 13 queries)",
        color=INK,
        x=0.01,
        ha="left",
    )
    fig.tight_layout()
    fig.savefig(out, dpi=150, facecolor=SURFACE)


def plot_tolerance(plt, rows: list[dict], out: Path) -> None:
    rows = [r for r in rows if r["objective"] == "input_tokens"]
    by = defaultdict(lambda: defaultdict(list))
    for r in rows:
        by[r["dataset"]][float(r["tie_tolerance"])].append(
            float(r["ratio_vs_always_combined"]) - 1
        )
    fig, ax = plt.subplots(figsize=(7.5, 4), facecolor=SURFACE)
    ax.axhline(0, color=INK_SECONDARY, linewidth=1, zorder=1)
    datasets = [d for d in DATASET_NAMES if d in by]
    for color, dataset in zip(SLOTS, datasets):
        tols = sorted(by[dataset])
        ys = [statistics.fmean(by[dataset][t]) * 100 for t in tols]
        xs = [t * 100 for t in tols]
        ax.plot(xs, ys, color=color, linewidth=2, marker="o", markersize=6, zorder=3)
        ax.annotate(
            DATASET_NAMES[dataset],
            (xs[-1], ys[-1]),
            xytext=(8, 0),
            textcoords="offset points",
            va="center",
            color=INK_SECONDARY,
        )
    special = sorted(
        (float(r["tie_tolerance"]), float(r["ratio_vs_always_combined"]) - 1)
        for r in rows
        if r["query"] == "skin_detailed AND fever"
    )
    if special:
        xs, ys = [t * 100 for t, _ in special], [v * 100 for _, v in special]
        ax.plot(
            xs,
            ys,
            color=SLOTS[2],
            linewidth=2,
            linestyle="--",
            marker="s",
            markersize=5,
            zorder=3,
        )
        ax.annotate(
            "Medical skin_detailed\n(sequential is cheapest)",
            (xs[-1], ys[-1]),
            xytext=(8, -4),
            textcoords="offset points",
            va="center",
            color=INK_SECONDARY,
            fontsize=9,
        )
    ax.set_xticks([t * 100 for t in sorted({float(r["tie_tolerance"]) for r in rows})])
    ax.set_xlim(right=max(float(r["tie_tolerance"]) for r in rows) * 100 + 4.5)
    _finish(
        ax,
        "Tie tolerance: optimizer cost vs. always-combined (input tokens)",
        "tie tolerance t (%)",
        "% vs. always-combined (mean over queries)",
    )
    fig.tight_layout()
    fig.savefig(out, dpi=150, facecolor=SURFACE)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("analysis_dir", type=Path)
    parser.add_argument("--setting", default="cheap-g5-k20")
    args = parser.parse_args(argv)
    try:
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        parser.error("matplotlib missing; run via `uv run --with matplotlib ...`")
    _style(plt)
    d = args.analysis_dir
    plot_gap(plt, _read(d / "q1_plan_gap.csv"), args.setting, d / "q1_gap.png")
    plot_tolerance(plt, _read(d / "tie_tolerance.csv"), d / "tie_tolerance.png")
    print(f"Saved {d / 'q1_gap.png'} and {d / 'tie_tolerance.png'}")


if __name__ == "__main__":
    main()
