"""Build the SemBench Medical symptom-text task: records, manifest, and task file.

Joins `text_symptoms_data.csv` with `patient_data_with_labels.csv` on
`patient_id` and derives one binary gold label per predicate from the committed
rules in `data/medical/categories.json`. Only the symptom text is ever sent to
Jev; the diagnosis is kept on each record for later failure analysis.

Network use is limited to one pinned, blobless SemBench fetch (or pass
`--source-dir` with the two CSVs). No API calls.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import random
import re
import subprocess
import tempfile
from collections import Counter
from collections.abc import Sequence
from pathlib import Path

from jev_milestone_1.common import canonical_json, digest_file
from jev_milestone_2.datasets import validate_task
from jev_milestone_2.tools.common import write_json_new

DEFAULT_REPO = "https://github.com/SemBench/SemBench"
DEFAULT_REVISION = "c4b2bcff3a5907148f504cfb6faea4c6d3f90e8f"
SYMPTOMS_FILE = "files/medical/data/text_symptoms_data.csv"
PATIENTS_FILE = "files/medical/data/patient_data_with_labels.csv"
SCENARIO = "medical_text_symptoms"


# ---------------------------------------------------------------------------
# Pure functions (tested offline)


def load_categories(path: Path) -> dict:
    import json

    rules = json.loads(path.read_text(encoding="utf-8"))
    diagnoses = set(rules.get("all_diagnoses", []))
    predicates = rules.get("predicates")
    if not diagnoses or not isinstance(predicates, dict) or len(predicates) < 2:
        raise ValueError("categories file needs all_diagnoses and >= 2 predicates")
    for name, rule in predicates.items():
        if not re.fullmatch(r"[a-z0-9_]{1,60}", name):
            raise ValueError(f"Invalid predicate name {name!r}")
        if not isinstance(rule.get("prompt"), str) or not rule["prompt"].strip():
            raise ValueError(f"Predicate {name} needs a prompt")
        if rule.get("rule") == "diagnosis":
            positives = set(rule.get("positive_diagnoses", []))
            if not positives or not positives <= diagnoses:
                raise ValueError(f"Predicate {name} lists unknown diagnoses")
        elif rule.get("rule") == "text_regex":
            re.compile(rule["pattern"])
            re.compile(rule.get("exclude_sentence_pattern") or "(?!)")
        else:
            raise ValueError(f"Predicate {name} has unknown rule {rule.get('rule')!r}")
    return rules


SENTENCE_END = re.compile(r"(?<=[.!?])\s+")


def label(rule: dict, diagnosis: str, text: str) -> int:
    """Diagnosis rule: listed diagnosis. Text rule: some sentence matches
    `pattern` and does not match `exclude_sentence_pattern`."""
    if rule["rule"] == "diagnosis":
        return int(diagnosis in rule["positive_diagnoses"])
    exclude = rule.get("exclude_sentence_pattern")
    return int(
        any(
            re.search(rule["pattern"], sentence, flags=re.IGNORECASE)
            and not (exclude and re.search(exclude, sentence, flags=re.IGNORECASE))
            for sentence in SENTENCE_END.split(text)
        )
    )


def build_records(
    symptoms: list[dict], patients: list[dict], categories: dict
) -> list[dict]:
    """One record per symptom row, in source order; fails on any join problem."""
    by_patient: dict[str, dict] = {}
    for row in patients:
        pid = row["patient_id"]
        if pid in by_patient:
            raise ValueError(f"Duplicate patient_id {pid} in patient data")
        by_patient[pid] = row
    known = set(categories["all_diagnoses"])
    records, seen = [], set()
    for index, row in enumerate(symptoms):
        sid, pid, text = (
            row.get("symptom_id"),
            row.get("patient_id"),
            row.get("symptoms"),
        )
        if not sid or sid in seen:
            raise ValueError(f"Source row {index} needs a unique symptom_id")
        if not isinstance(text, str) or not text.strip():
            raise ValueError(f"Source row {index} has no symptom text")
        if pid not in by_patient:
            raise ValueError(
                f"Source row {index}: patient_id {pid} not in patient data"
            )
        diagnosis = by_patient[pid]["text_diagnosis"].strip()
        if diagnosis not in known:
            raise ValueError(f"Diagnosis {diagnosis!r} is not in the categories file")
        seen.add(sid)
        records.append(
            {
                "id": sid,
                "text": text,
                "gold": {
                    name: label(rule, diagnosis, text)
                    for name, rule in categories["predicates"].items()
                },
                "diagnosis": diagnosis,
                "patient_id": pid,
                "source_row": index,
            }
        )
    return records


def stratified_subset(
    records: list[dict], per_group: int, seed: int, key: str = "diagnosis"
) -> list[dict]:
    """`per_group` rows from every value of `record[key]`, seeded, in source order."""
    groups: dict[str, list[int]] = {}
    for i, record in enumerate(records):
        groups.setdefault(str(record[key]), []).append(i)
    if per_group < 1 or any(len(g) < per_group for g in groups.values()):
        raise ValueError(f"Rows per {key} must be between 1 and the smallest group")
    rng = random.Random(seed)
    chosen = []
    for value in sorted(groups):
        chosen += rng.sample(groups[value], per_group)
    return [records[i] for i in sorted(chosen)]


def build_task(categories: dict, revision: str, repo: str) -> dict:
    task = {
        "dataset": {
            "name": "SemBench",
            "scenario": SCENARIO,
            "revision": revision,
            "source_url": repo,
        },
        "id_column": "symptom_id",
        "text_column": "symptoms",
        "predicates": {},
    }
    for name, rule in categories["predicates"].items():
        if rule["rule"] == "diagnosis":
            source = (
                "Derived from SemBench text_diagnosis (patient_data_with_labels.csv) via "
                "data/medical/categories.json: positive for "
                + ", ".join(sorted(rule["positive_diagnoses"]))
            )
        else:
            source = (
                "Derived from the symptom text via data/medical/categories.json: "
                f"positive when it matches /{rule['pattern']}/i"
            )
        task["predicates"][name] = {
            "kind": "semantic",
            "prompt": rule["prompt"],
            "label_column": f"{name}_label",
            "label_source": source,
            "positive_values": ["1"],
            "negative_values": ["0"],
        }
    return validate_task(task)


def write_dataset(
    path: Path,
    records: list[dict],
    task: dict,
    extra: dict,
    group_key: str = "diagnosis",
) -> None:
    """Write records JSONL plus `<stem>.manifest.json` (refuses to overwrite)."""
    manifest_path = path.with_suffix(".manifest.json")
    if path.exists() or manifest_path.exists():
        raise ValueError(f"{path} or its manifest already exists; never overwritten")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8") as stream:
        for record in records:
            stream.write(canonical_json(record) + "\n")
    names = list(task["predicates"])
    write_json_new(
        manifest_path,
        {
            "dataset": task["dataset"],
            "task": task,
            "task_canonical_sha256": hashlib.sha256(
                canonical_json(task).encode("utf-8")
            ).hexdigest(),
            "sample_rows": len(records),
            "sample_sha256": digest_file(path),
            "gold_positive_counts": {
                n: sum(r["gold"][n] for r in records) for n in names
            },
            f"{group_key}_counts": dict(
                sorted(Counter(str(r[group_key]) for r in records).items())
            ),
            "duplicate_texts": len(records) - len({r["text"] for r in records}),
            "model_input": "text only; gold and metadata fields are never sent",
            **extra,
        },
    )


# ---------------------------------------------------------------------------
# I/O


def _git(*args: str, cwd: Path | None = None) -> bytes:
    return subprocess.run(
        ["git", *args], cwd=cwd, check=True, capture_output=True
    ).stdout


def fetch_sources(repo: str, revision: str, dest: Path) -> str:
    """Blobless clone, then read only the two CSVs at the pinned revision."""
    checkout = dest / "sembench"
    _git("clone", "--quiet", "--filter=blob:none", "--no-checkout", repo, str(checkout))
    resolved = (
        _git("rev-parse", f"{revision}^{{commit}}", cwd=checkout).decode().strip()
    )
    for name in (SYMPTOMS_FILE, PATIENTS_FILE):
        (dest / Path(name).name).write_bytes(
            _git("show", f"{resolved}:{name}", cwd=checkout)
        )
    return resolved


def _read_csv(path: Path) -> list[dict]:
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--categories", type=Path, default=Path("data/medical/categories.json")
    )
    parser.add_argument(
        "--output", type=Path, default=Path("data/sembench_medical.jsonl")
    )
    parser.add_argument(
        "--task-output", type=Path, default=Path("data/medical_task.json")
    )
    parser.add_argument(
        "--subset-output", type=Path, default=Path("data/sembench_medical_pilot.jsonl")
    )
    parser.add_argument(
        "--per-diagnosis", type=int, default=4, help="Rows per diagnosis in the subset"
    )
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--repo", default=DEFAULT_REPO)
    parser.add_argument("--revision", default=DEFAULT_REVISION)
    parser.add_argument(
        "--source-dir", type=Path, help="Local dir with the two CSVs; skips the fetch"
    )
    args = parser.parse_args(argv)
    for path in (args.output, args.task_output, args.subset_output):
        if path.suffix not in (".jsonl", ".json"):
            parser.error(f"{path} must be .jsonl or .json")
        if path.exists() or path.with_suffix(".manifest.json").exists():
            parser.error(f"{path} already exists; outputs are never overwritten")

    try:
        categories = load_categories(args.categories)
        with tempfile.TemporaryDirectory() as scratch:
            if args.source_dir:
                src, revision = args.source_dir, args.revision
            else:
                src = Path(scratch)
                revision = fetch_sources(args.repo, args.revision, src)
            symptoms_path = src / Path(SYMPTOMS_FILE).name
            patients_path = src / Path(PATIENTS_FILE).name
            source_hashes = {
                SYMPTOMS_FILE: digest_file(symptoms_path),
                PATIENTS_FILE: digest_file(patients_path),
            }
            records = build_records(
                _read_csv(symptoms_path), _read_csv(patients_path), categories
            )
        subset = stratified_subset(records, args.per_diagnosis, args.seed)
        task = build_task(categories, revision, args.repo)
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as error:
        parser.error(str(error))

    provenance = {
        "dataset_repo": args.repo,
        "source_files": source_hashes,
        "categories_file": str(args.categories),
        "categories_sha256": digest_file(args.categories),
        "source_rows": len(records),
    }
    write_json_new(args.task_output, task)
    write_dataset(
        args.output,
        records,
        task,
        {**provenance, "sampling_method": "all rows, source order"},
    )
    write_dataset(
        args.subset_output,
        subset,
        task,
        {
            **provenance,
            "sampling_method": f"stratified: {args.per_diagnosis} rows per diagnosis, "
            f"seed {args.seed}, sorted by source row",
            "sample_seed": args.seed,
        },
    )
    counts = {
        n: sum(r["gold"][n] for r in records) / len(records) for n in task["predicates"]
    }
    print(f"SemBench {revision[:12]}: {len(records)} records, subset {len(subset)}")
    for name, rate in counts.items():
        print(f"  {name:14s} gold rate {rate:.3f}")
    print(f"Wrote {args.output}, {args.subset_output}, {args.task_output}")


if __name__ == "__main__":
    main()
