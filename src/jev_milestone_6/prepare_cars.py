"""Build the SemBench Cars complaint task: an enriched 600-row sample of NHTSA complaints.

SemBench's Cars scenario takes its text complaints from
`nhtsa_component_classification.csv` (157,269 NHTSA complaints) inside
`nhtsa-dataset.zip` on Google Drive. Drive files have no revisions, so the zip is
pinned by SHA-256 and the build fails if it ever changes.

Crash, injury and fire are rare (5%, 3%, 1%), so the sample is enriched:
half crash complaints and half non-crash complaints, seeded. Gold labels are the
fields NHTSA filed with each complaint (`data/cars/predicates.json`). Only the
complaint narrative is sent to Jev. No API calls.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import random
import tempfile
import urllib.request
import zipfile
from collections.abc import Sequence
from pathlib import Path

from jev_milestone_1.common import digest_file
from jev_milestone_2.datasets import validate_task
from jev_milestone_2.tools.common import write_json_new

from .prepare_medical import stratified_subset, write_dataset

DRIVE_FILE_ID = "1ER5pooCIi2q6ZTYUrJw_ha_X3byNQB9M"
DRIVE_URL = (
    "https://drive.usercontent.google.com/download"
    f"?id={DRIVE_FILE_ID}&export=download&confirm=t"
)
ZIP_SHA256 = "22a287c85c3f3d5e27372ea2a5db3f642352e4a21186bfd0dbcf3f3a687f068e"
CSV_MEMBER = "nhtsa_dataset/nhtsa_component_classification.csv"
CSV_SHA256 = "9578a2e6e3fbec717c8237d4a53d8d09aaeffbcaab439a3cca3b8c2d072a8c9e"
SEMBENCH_REPO = "https://github.com/SemBench/SemBench"
SEMBENCH_REVISION = "c4b2bcff3a5907148f504cfb6faea4c6d3f90e8f"
METADATA = (
    "component_class",
    "numberOfInjuries",
    "make",
    "model",
    "modelYear",
    "crash_flag",
)


# ---------------------------------------------------------------------------
# Pure functions (tested offline)


def load_predicates(path: Path) -> dict:
    spec = json.loads(path.read_text(encoding="utf-8"))
    predicates = spec.get("predicates")
    if not isinstance(predicates, dict) or len(predicates) < 2:
        raise ValueError("predicates file needs at least two predicates")
    for name, rule in predicates.items():
        if not rule.get("prompt") or not rule.get("column"):
            raise ValueError(f"Predicate {name} needs prompt and column")
        if rule.get("rule", "values") not in ("values", "greater_than_zero"):
            raise ValueError(f"Predicate {name} has unknown rule")
        if rule.get("rule", "values") == "values" and not rule.get("positive_values"):
            raise ValueError(f"Predicate {name} needs positive_values")
    return spec


def label(rule: dict, row: dict) -> int:
    value = row[rule["column"]]
    if rule.get("rule") == "greater_than_zero":
        return int(int(value) > 0)
    return int(value in rule["positive_values"])


def build_records(rows: list[dict], spec: dict) -> list[dict]:
    """One record per complaint, in source order; ids are NHTSA ODI numbers."""
    records, seen = [], set()
    for index, row in enumerate(rows):
        odi, text = row.get("odiNumber"), row.get("summary")
        if not odi or odi in seen:
            raise ValueError(f"Source row {index} needs a unique odiNumber")
        if not isinstance(text, str) or not text.strip():
            raise ValueError(f"Source row {index} has no complaint text")
        if row.get("crash") not in ("True", "False"):
            raise ValueError(f"Source row {index} has an invalid crash flag")
        seen.add(odi)
        records.append(
            {
                "id": odi,
                "text": text,
                "gold": {n: label(r, row) for n, r in spec["predicates"].items()},
                "component_class": row["component_class"],
                "numberOfInjuries": row["numberOfInjuries"],
                "make": row.get("make"),
                "model": row.get("model"),
                "modelYear": row.get("modelYear"),
                "crash_flag": row["crash"],
                "source_row": index,
            }
        )
    return records


def build_task(spec: dict) -> dict:
    task = {
        "dataset": {
            "name": "SemBench",
            "scenario": "cars_text_complaints",
            "revision": SEMBENCH_REVISION,
            "source_url": SEMBENCH_REPO,
        },
        "id_column": "odiNumber",
        "text_column": "summary",
        "predicates": {},
    }
    for name, rule in spec["predicates"].items():
        how = (
            f"{rule['column']} > 0"
            if rule.get("rule") == "greater_than_zero"
            else f"{rule['column']} in {rule['positive_values']}"
        )
        task["predicates"][name] = {
            "kind": "semantic",
            "prompt": rule["prompt"],
            "label_column": f"{name}_label",
            "label_source": "NHTSA complaint field as filed (SemBench Cars "
            f"nhtsa_component_classification.csv): positive when {how}",
            "positive_values": ["1"],
            "negative_values": ["0"],
        }
    return validate_task(task)


# ---------------------------------------------------------------------------
# I/O


def _sha256(path: Path) -> str:
    return digest_file(path)


def download_zip(dest: Path) -> Path:
    path = dest / "nhtsa-dataset.zip"
    request = urllib.request.Request(DRIVE_URL, headers={"User-Agent": "python-urllib"})
    with (
        urllib.request.urlopen(request, timeout=600) as response,
        path.open("wb") as fh,
    ):
        while chunk := response.read(1 << 20):
            fh.write(chunk)
    return path


def read_complaints(zip_path: Path, dest: Path) -> list[dict]:
    if _sha256(zip_path) != ZIP_SHA256:
        raise ValueError("nhtsa-dataset.zip does not match the pinned SHA-256")
    with zipfile.ZipFile(zip_path) as archive:
        archive.extract(CSV_MEMBER, dest)
    csv_path = dest / CSV_MEMBER
    if _sha256(csv_path) != CSV_SHA256:
        raise ValueError("Complaints CSV does not match the pinned SHA-256")
    csv.field_size_limit(10**8)
    with csv_path.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--predicates", type=Path, default=Path("data/cars/predicates.json")
    )
    parser.add_argument("--output", type=Path, default=Path("data/sembench_cars.jsonl"))
    parser.add_argument("--task-output", type=Path, default=Path("data/cars_task.json"))
    parser.add_argument(
        "--subset-output", type=Path, default=Path("data/sembench_cars_pilot.jsonl")
    )
    parser.add_argument(
        "--per-crash-group",
        type=int,
        default=300,
        help="Rows with crash=True and with crash=False",
    )
    parser.add_argument("--subset-per-crash-group", type=int, default=20)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument(
        "--zip", type=Path, help="Local nhtsa-dataset.zip; skips the download"
    )
    args = parser.parse_args(argv)
    for path in (args.output, args.task_output, args.subset_output):
        if path.exists() or path.with_suffix(".manifest.json").exists():
            parser.error(f"{path} already exists; outputs are never overwritten")
    try:
        spec = load_predicates(args.predicates)
        with tempfile.TemporaryDirectory() as scratch:
            zip_path = args.zip or download_zip(Path(scratch))
            records = build_records(read_complaints(zip_path, Path(scratch)), spec)
        sample = stratified_subset(
            records, args.per_crash_group, args.seed, key="crash_flag"
        )
        subset = stratified_subset(
            sample, args.subset_per_crash_group, args.seed, key="crash_flag"
        )
        task = build_task(spec)
    except (OSError, ValueError, KeyError, zipfile.BadZipFile) as error:
        parser.error(str(error))

    provenance = {
        "dataset_repo": SEMBENCH_REPO,
        "source_download": DRIVE_URL,
        "source_files": {"nhtsa-dataset.zip": ZIP_SHA256, CSV_MEMBER: CSV_SHA256},
        "source_rows": len(records),
        "source_gold_rates": {
            n: sum(r["gold"][n] for r in records) / len(records)
            for n in task["predicates"]
        },
        "predicates_file": str(args.predicates),
        "predicates_sha256": digest_file(args.predicates),
        "sample_seed": args.seed,
        "metadata_fields_not_sent": list(METADATA),
    }
    write_json_new(args.task_output, task)
    write_dataset(
        args.output,
        sample,
        task,
        {
            **provenance,
            "sampling_method": f"enriched: {args.per_crash_group} crash and "
            f"{args.per_crash_group} non-crash complaints, seed {args.seed}, source order",
        },
        group_key="crash_flag",
    )
    write_dataset(
        args.subset_output,
        subset,
        task,
        {
            **provenance,
            "sampling_method": f"pilot: {args.subset_per_crash_group} crash and "
            f"{args.subset_per_crash_group} non-crash rows of the {len(sample)}-row "
            f"sample, seed {args.seed}, source order",
        },
        group_key="crash_flag",
    )
    print(
        f"NHTSA complaints: {len(records)} source rows; sample {len(sample)}, pilot {len(subset)}"
    )
    for name in task["predicates"]:
        rate = sum(r["gold"][name] for r in sample) / len(sample)
        print(f"  {name:10s} sample gold rate {rate:.3f}")
    print(f"Wrote {args.output}, {args.subset_output}, {args.task_output}")


if __name__ == "__main__":
    main()
