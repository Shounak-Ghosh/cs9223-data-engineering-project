import json
import sys
from collections import Counter
from pathlib import Path
from types import SimpleNamespace

import pytest

from jev_milestone_2.datasets import check_sample_manifest, load_task, validate_task
from jev_milestone_6.prepare_medical import (
    build_records,
    build_task,
    label,
    load_categories,
    stratified_subset,
    write_dataset,
)
from jev_milestone_6.summary import build_summary, load_report, main, to_markdown

ROOT = Path(__file__).resolve().parents[1]
CATEGORIES = ROOT / "data" / "medical" / "categories.json"


@pytest.fixture
def categories():
    return load_categories(CATEGORIES)


def fake_sources(per_diagnosis=3):
    diagnoses = ["acne", "malaria", "common cold", "migraine"]
    texts = {
        "acne": "I have pimples and blackheads on my face.",
        "malaria": "I have a high fever and chills. My head hurts.",
        "common cold": "My nose is runny. I have low temperatures at night.",
        "migraine": "My temperature has been fluctuating. My head pounds.",
    }
    symptoms, patients = [], []
    for d in diagnoses:
        for i in range(per_diagnosis):
            pid = f"p-{d}-{i}"
            symptoms.append(
                {"symptoms": texts[d], "patient_id": pid, "symptom_id": f"s-{d}-{i}"}
            )
            patients.append({"patient_id": pid, "text_diagnosis": d})
    return symptoms, patients


# Labels and joins


def test_categories_file_is_valid_and_covers_all_diagnoses(categories):
    assert len(categories["all_diagnoses"]) == 24
    assert set(categories["predicates"]) == {
        "skin",
        "infectious",
        "respiratory",
        "fever",
        "skin_detailed",
    }
    assert (
        categories["predicates"]["skin"]["positive_diagnoses"]
        == categories["predicates"]["skin_detailed"]["positive_diagnoses"]
    )
    assert len(categories["predicates"]["skin_detailed"]["prompt"]) > 4 * len(
        categories["predicates"]["skin"]["prompt"]
    )


@pytest.mark.parametrize(
    "text,expected",
    [
        ("I have a high fever.", 1),
        ("I regularly have fevers and headaches.", 1),
        ("I've had high temperatures at night.", 1),
        ("I'm running a temperature.", 1),
        ("I feel feverish.", 1),
        ("I have low temperatures. My pee is cloudy.", 0),
        ("I have a low body temperature.", 0),
        ("My body's temperature has been fluctuating often.", 0),
        ("My skin reacts to changes in temperature or humidity.", 0),
        ("I have been experiencing temperature changes.", 0),
        ("I have chills and I'm sweating a lot.", 0),
        ("My temperature keeps changing. Now I also have a fever.", 1),
    ],
)
def test_fever_rule(categories, text, expected):
    assert label(categories["predicates"]["fever"], "malaria", text) == expected


def test_build_records_labels_and_keeps_diagnosis_out_of_text(categories):
    symptoms, patients = fake_sources()
    records = build_records(symptoms, patients, categories)
    assert len(records) == 12
    by_dx = {r["diagnosis"]: r["gold"] for r in records}
    assert by_dx["acne"] == {
        "skin": 1,
        "infectious": 0,
        "respiratory": 0,
        "fever": 0,
        "skin_detailed": 1,
    }
    assert by_dx["malaria"]["infectious"] == 1 and by_dx["malaria"]["fever"] == 1
    assert (
        by_dx["common cold"]["respiratory"] == 1 and by_dx["common cold"]["fever"] == 0
    )
    assert by_dx["migraine"] == dict.fromkeys(by_dx["migraine"], 0)
    for r in records:
        assert r["diagnosis"] not in r["text"].lower()
        assert "gold" not in r["text"]


@pytest.mark.parametrize(
    "problem",
    ["missing_patient", "duplicate_patient", "duplicate_symptom", "unknown_dx"],
)
def test_build_records_fails_on_bad_joins(categories, problem):
    symptoms, patients = fake_sources()
    if problem == "missing_patient":
        patients = patients[1:]
    elif problem == "duplicate_patient":
        patients.append(dict(patients[0]))
    elif problem == "duplicate_symptom":
        symptoms[1]["symptom_id"] = symptoms[0]["symptom_id"]
    else:
        patients[0]["text_diagnosis"] = "unknown disease"
    with pytest.raises(ValueError):
        build_records(symptoms, patients, categories)


def test_stratified_subset_is_balanced_deterministic_and_ordered(categories):
    records = build_records(*fake_sources(per_diagnosis=5), categories)
    a = stratified_subset(records, 2, seed=1)
    assert a == stratified_subset(records, 2, seed=1)
    assert Counter(r["diagnosis"] for r in a) == dict.fromkeys(
        ["acne", "malaria", "common cold", "migraine"], 2
    )
    assert [r["source_row"] for r in a] == sorted(r["source_row"] for r in a)
    assert [r["id"] for r in a] != [
        r["id"] for r in stratified_subset(records, 2, seed=2)
    ]
    with pytest.raises(ValueError):
        stratified_subset(records, 6, seed=1)


def test_task_passes_validation_and_manifest_check(tmp_path, categories):
    task = build_task(categories, "abc123", "https://example.org/sembench")
    assert validate_task(task) is task
    assert {p["label_column"] for p in task["predicates"].values()} == {
        f"{n}_label" for n in task["predicates"]
    }
    task_path = tmp_path / "task.json"
    task_path.write_text(json.dumps(task))
    records = build_records(*fake_sources(), categories)
    data = tmp_path / "medical.jsonl"
    write_dataset(data, records, task, {"source_rows": len(records)})
    manifest = check_sample_manifest(data, load_task(task_path))
    assert manifest["gold_positive_counts"]["skin"] == 3
    with pytest.raises(ValueError):
        write_dataset(data, records, task, {})  # never overwrites


def test_committed_dataset_matches_categories(categories):
    """The committed data was built from the committed rules."""
    data = ROOT / "data" / "sembench_medical.jsonl"
    records = [json.loads(line) for line in data.read_text().splitlines()]
    assert len(records) == 1200
    assert Counter(r["diagnosis"] for r in records) == dict.fromkeys(
        categories["all_diagnoses"], 50
    )
    for r in records:
        for name, rule in categories["predicates"].items():
            assert r["gold"][name] == label(rule, r["diagnosis"], r["text"]), (
                r["id"],
                name,
            )
    manifest = check_sample_manifest(
        data, load_task(ROOT / "data" / "medical_task.json")
    )
    assert manifest["sample_rows"] == 1200


def test_runner_sends_only_text(monkeypatch, categories):
    from jev_milestone_2.experiment import Plan, run_experiment

    monkeypatch.setitem(
        sys.modules,
        "typesafe_sdk",
        SimpleNamespace(Noul=lambda **kwargs: kwargs, TypeSafeError=RuntimeError),
    )
    records = build_records(*fake_sources(per_diagnosis=1), categories)
    task = build_task(categories, "abc", "https://example.org")
    prompts = {n: p["prompt"] for n, p in task["predicates"].items()}
    states = []

    class Client:
        def system_one(self, *, state, questions):
            states.append(state)
            return SimpleNamespace(
                model="m",
                request_id="r",
                nouls={n: SimpleNamespace(noul=0.9) for n in questions},
                usage=SimpleNamespace(input_tokens=10, output_tokens=1),
            )

    run_experiment(
        records, [Plan("combined", ("skin", "fever"))], client=Client(), prompts=prompts
    )
    assert states == [r["text"] for r in records]


# jev-summary


M5 = ROOT / "results" / "milestone5"


def test_summary_on_committed_milestone5_reports():
    reports = [
        load_report(M5 / "sembench-replay"),
        load_report(M5 / "goemotions-replay"),
    ]
    summary = build_summary(reports, "cheap-g5-k20")
    assert len(summary["baselines"]) == 5 * 4  # 5 queries x 4 strategies
    assert len(summary["optimizer"]) == 5
    movie = {
        r["strategy"]: r
        for r in summary["baselines"]
        if r["query"] == "acting_quality AND positive"
    }
    assert movie["Always-combined"]["input_tokens"] == 32956
    assert movie["Always-combined"]["is_oracle_tokens"] is True
    assert movie["Always-separate"]["calls"] == 200
    assert movie["Worst fixed order"]["input_tokens"] == 50889
    opt = next(r for r in summary["optimizer"] if r["dataset"] == "sembench-movie")
    assert opt["picked_oracle_plan"] == pytest.approx(0.95)
    assert opt["mean_calls"] > 100
    md = to_markdown(summary, "cheap-g5-k20")
    assert "Always-combined ★" in md and "+10.8%" in md


def test_summary_prefers_token_baselines_and_keeps_both_objectives(tmp_path):
    token = load_report(M5 / "sembench-replay")
    latency = json.loads(json.dumps(token["summary"]))
    q = latency["queries"]["acting_quality AND positive"]
    refs = q["optimizer"]["cheap-g5-k20"]["summary"]["reference_plans"]
    refs["best_fixed_order"], refs["worst_fixed_order"] = (
        refs["worst_fixed_order"],
        refs["best_fixed_order"],
    )
    fake = {
        "dir": tmp_path,
        "manifest": {**token["manifest"], "objective": "latency"},
        "summary": latency,
        "runs": token["runs"],
    }
    summary = build_summary([fake, token], "cheap-g5-k20")
    best = next(r for r in summary["baselines"] if r["strategy"] == "Best fixed order")
    assert best["plan"] == "sequential:acting_quality,positive"  # token view wins
    assert [r["objective"] for r in summary["optimizer"]] == ["latency", "input_tokens"]


def test_summary_cli_writes_outputs_and_refuses_existing(tmp_path, capsys):
    out = tmp_path / "summary"
    main(["--reports", str(M5 / "sembench-replay"), "--output-dir", str(out)])
    assert {p.name for p in out.iterdir()} == {
        "baselines.csv",
        "optimizer.csv",
        "milestone7_handoff.csv",
        "summary.md",
        "manifest.json",
    }
    assert json.loads((out / "manifest.json").read_text())["api_calls_made"] == 0
    with pytest.raises(SystemExit):
        main(["--reports", str(M5 / "sembench-replay"), "--output-dir", str(out)])
    with pytest.raises(SystemExit):
        main(
            [
                "--reports",
                str(M5 / "sembench-replay"),
                "--setting",
                "cheap-g99-k20",
                "--output-dir",
                str(tmp_path / "other"),
            ]
        )


# Cars (NHTSA complaints)


from jev_milestone_6 import prepare_cars  # noqa: E402

CARS_SPEC = ROOT / "data" / "cars" / "predicates.json"


def fake_complaints():
    rows = []
    for i, (crash, injuries, component) in enumerate(
        [
            ("True", "2", "AIR BAGS"),
            ("True", "0", "SERVICE BRAKES"),
            ("False", "0", "ENGINE"),
            ("False", "1", "AIR BAGS"),
            ("True", "0", "STEERING"),
            ("False", "0", "SERVICE BRAKES"),
        ]
    ):
        rows.append(
            {
                "odiNumber": str(1000 + i),
                "summary": f"Complaint narrative number {i}.",
                "crash": crash,
                "fire": "False",
                "numberOfInjuries": injuries,
                "component_class": component,
                "make": "MAKE",
                "model": "MODEL",
                "modelYear": "2020",
                "vin": "SECRETVIN",
            }
        )
    return rows


def test_cars_labels_come_from_filed_fields():
    spec = prepare_cars.load_predicates(CARS_SPEC)
    records = prepare_cars.build_records(fake_complaints(), spec)
    golds = [r["gold"] for r in records]
    assert golds[0] == {"crash": 1, "injury": 1, "airbags": 1, "brakes": 0}
    assert golds[1] == {"crash": 1, "injury": 0, "airbags": 0, "brakes": 1}
    assert golds[3] == {"crash": 0, "injury": 1, "airbags": 1, "brakes": 0}
    for record in records:
        assert "vin" not in record and "SECRETVIN" not in json.dumps(record)
        assert record["text"].startswith("Complaint narrative")


def test_cars_rejects_bad_rows():
    spec = prepare_cars.load_predicates(CARS_SPEC)
    rows = fake_complaints()
    rows[1]["odiNumber"] = rows[0]["odiNumber"]
    with pytest.raises(ValueError):
        prepare_cars.build_records(rows, spec)
    rows = fake_complaints()
    rows[2]["crash"] = "maybe"
    with pytest.raises(ValueError):
        prepare_cars.build_records(rows, spec)


def test_cars_enriched_sample_is_balanced():
    spec = prepare_cars.load_predicates(CARS_SPEC)
    records = prepare_cars.build_records(fake_complaints(), spec)
    sample = stratified_subset(records, 2, seed=0, key="crash_flag")
    assert Counter(r["crash_flag"] for r in sample) == {"True": 2, "False": 2}


def test_cars_zip_must_match_pinned_hash(tmp_path):
    bogus = tmp_path / "nhtsa-dataset.zip"
    bogus.write_bytes(b"not the real archive")
    with pytest.raises(ValueError, match="pinned SHA-256"):
        prepare_cars.read_complaints(bogus, tmp_path)


def test_committed_cars_dataset_matches_rules():
    spec = prepare_cars.load_predicates(CARS_SPEC)
    task = prepare_cars.build_task(spec)
    data = ROOT / "data" / "sembench_cars.jsonl"
    records = [json.loads(line) for line in data.read_text().splitlines()]
    assert len(records) == 600
    assert Counter(r["crash_flag"] for r in records) == {"True": 300, "False": 300}
    for r in records:
        row = {
            "crash": r["crash_flag"],
            "numberOfInjuries": r["numberOfInjuries"],
            "component_class": r["component_class"],
        }
        assert r["gold"] == {
            n: prepare_cars.label(rule, row) for n, rule in spec["predicates"].items()
        }
    manifest = check_sample_manifest(data, load_task(ROOT / "data" / "cars_task.json"))
    assert manifest["task"] == task
    pilot = [
        json.loads(line)
        for line in (ROOT / "data" / "sembench_cars_pilot.jsonl")
        .read_text()
        .splitlines()
    ]
    assert {r["id"] for r in pilot} <= {r["id"] for r in records} and len(pilot) == 40


def test_handoff_lists_non_oracle_or_mispredicted_seeds():
    report = load_report(M5 / "sembench-replay")
    rows = build_summary([report], "cheap-g5-k20")["handoff"]
    agg = report["summary"]["queries"]["acting_quality AND positive"]["optimizer"]
    non_oracle = round((1 - agg["cheap-g5-k20"]["summary"]["picked_oracle_plan"]) * 20)
    assert sum(r["chosen"] != r["oracle_plan"] for r in rows) == non_oracle
    assert all(
        r["chosen"] != r["oracle_plan"] or abs(r["prediction_error"]) > 0.10
        for r in rows
    )
