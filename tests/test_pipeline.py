from __future__ import annotations

import json
from datetime import date
from pathlib import Path

import duckdb
import pandas as pd
import pytest

from command_center.generate import COLUMNS, generate
from command_center.pipeline import build, inputs, load_rules, quality_summary


@pytest.fixture
def snapshot(tmp_path):
    data = tmp_path / "data"
    out = tmp_path / "out"
    generate(data, 180)
    return data, out


def test_generation_deterministic(tmp_path):
    a, b = tmp_path / "a", tmp_path / "b"
    assert generate(a, 100) == generate(b, 100)
    for path in a.iterdir():
        assert path.read_bytes() == (b / path.name).read_bytes()


def test_generation_rejects_small_snapshot(tmp_path):
    with pytest.raises(ValueError):
        generate(tmp_path, 99)


def test_contract_rejects_schema(snapshot):
    data, _ = snapshot
    frame = pd.read_csv(data / "enrollments.csv")
    frame.drop(columns=["status"]).to_csv(data / "enrollments.csv", index=False)
    with pytest.raises(ValueError, match="schema"):
        inputs(data)


def test_contract_rejects_duplicate_source_id(snapshot):
    data, _ = snapshot
    frame = pd.read_csv(data / "enrollments.csv")
    frame.loc[1, "row_id"] = frame.loc[0, "row_id"]
    frame.to_csv(data / "enrollments.csv", index=False)
    with pytest.raises(ValueError, match="key"):
        inputs(data)


def test_bad_dimension(snapshot):
    data, _ = snapshot
    courses = pd.read_csv(data / "courses.csv")
    courses.loc[0, "workload_hours"] = -5
    courses.to_csv(data / "courses.csv", index=False)
    with pytest.raises(ValueError, match="workload"):
        inputs(data)


def test_duplicate_dimension(snapshot):
    data, _ = snapshot
    schools = pd.read_csv(data / "schools.csv")
    schools.loc[1, "school_id"] = schools.loc[0, "school_id"]
    schools.to_csv(data / "schools.csv", index=False)
    with pytest.raises(ValueError, match="key"):
        inputs(data)


def test_snapshot_invariants(snapshot):
    data, out = snapshot
    report = build(data, out)
    assert report["raw_rows"] == report["accepted_rows"] + report["quarantined_rows"]
    assert report["quarantined_rows"] > 0
    assert report["quality_gate"] == "REVIEW"
    with duckdb.connect(str(out / "governance.duckdb"), read_only=True) as db:
        assert db.execute("SELECT sum(accepted) FROM mart_school").fetchone()[0] == report["accepted_rows"]
        assert db.execute("SELECT sum(accepted) FROM mart_region").fetchone()[0] == report["accepted_rows"]
        assert db.execute("SELECT count(DISTINCT enrollment_id) FROM fact_enrollment").fetchone()[0] == report[
            "accepted_rows"]
        assert db.execute("SELECT count(*) FROM violations").fetchone()[0] == report["total_violations"]
        assert db.execute("SELECT count(*) FROM fact_enrollment WHERE freshness_warning").fetchone()[0] == report[
            "accepted_with_freshness_warning"]


def test_idempotent(snapshot):
    data, out = snapshot
    first = build(data, out)
    csv = (out / "rule_metrics.csv").read_bytes()
    second = build(data, out)
    assert first == second
    assert csv == (out / "rule_metrics.csv").read_bytes()


def test_as_of_changes_run_id(snapshot):
    data, out = snapshot
    assert build(data, out)["run_id"] != build(data, out, date(2026, 2, 20))["run_id"]


def test_reject_same_directory(snapshot):
    data, _ = snapshot
    with pytest.raises(ValueError, match="separate"):
        build(data, data)


def test_score_formula():
    assert quality_summary([{"passed": 8, "evaluated": 10, "weight": 3},
                            {"passed": 10, "evaluated": 10, "weight": 1}]) == 85.0
    with pytest.raises(ValueError):
        quality_summary([])


def test_metadata_matches_engine():
    root = Path(__file__).resolve().parents[1]
    catalog = pd.read_csv(root / "governance/catalog.csv")
    lineage = pd.read_csv(root / "governance/lineage.csv")
    assert catalog.asset.is_unique
    assert not catalog.isna().any().any()
    assert set(lineage.source) | set(lineage.target) <= set(catalog.asset)
    assert len(load_rules()) == 9


def test_targeted_rules(snapshot):
    data, out = snapshot
    base = ["R000001", "M000001", "S000001", "E001", "C01",
            "2025-01-01", "2026-01-01", "ACTIVE", "10"]
    records = [base.copy() for _ in range(11)]
    for i, record in enumerate(records, 1):
        record[0] = f"R{i:06d}"
        record[1] = f"M{i:06d}"
    # One controlled fault per row, and one deliberate duplicate.
    records[1][2] = ""
    records[2][1] = records[0][1]
    records[3][2] = "INVALID"
    records[4][3] = "UNKNOWN"
    records[5][4] = "UNKNOWN"
    records[6][7] = "INVALID"
    records[7][8] = "-5"
    records[8][5] = "2025-02-30"
    records[9][6] = "2025-12-15"
    records[10][6] = "2025-12-16"  # Exactly 30 days before as_of.
    pd.DataFrame(records, columns=COLUMNS).to_csv(data / "enrollments.csv", index=False)
    summary = build(data, out)
    actual = pd.read_csv(out / "violations.csv")
    for number, rule in [(2, "R01"), (3, "R02"), (4, "R03"), (5, "R04"), (6, "R05"),
                         (7, "R06"), (8, "R07"), (9, "R08"), (10, "R09")]:
        assert ((actual.row_id == f"R{number:06d}") & (actual.rule_id == rule)).any()
    assert not (actual.row_id == "R000011").any()
    assert summary["accepted_with_freshness_warning"] == 1
    assert "R000010" not in set(pd.read_csv(out / "quarantine.csv").row_id)


def test_clean_snapshot_passes(snapshot):
    data, out = snapshot
    frame = pd.DataFrame([["R000001", "M000001", "S000001", "E001", "C01",
                           "2025-01-01", "2026-01-01", "COMPLETED", "120"]], columns=COLUMNS)
    frame.to_csv(data / "enrollments.csv", index=False)
    report = build(data, out)
    assert report["quality_gate"] == "PASS"
    assert report["weighted_quality_pct"] == 100
    assert report["quarantined_rows"] == 0
    assert json.loads((out / "summary.json").read_text()) == report


def test_cli_generate_and_gate(monkeypatch, tmp_path, capsys):
    from command_center.cli import main

    data, out = tmp_path / "data", tmp_path / "output"
    monkeypatch.setattr("sys.argv", ["cli", "--generate", "--rows", "100",
                                      "--data", str(data), "--out", str(out)])
    main()
    assert json.loads(capsys.readouterr().out)["raw_rows"] == 101
    monkeypatch.setattr("sys.argv", ["cli", "--data", str(data), "--out", str(out), "--enforce-gate"])
    with pytest.raises(SystemExit) as result:
        main()
    assert result.value.code == 2


def test_rule_configuration_validation(monkeypatch, tmp_path):
    from command_center import pipeline

    (tmp_path / "governance").mkdir()
    path = tmp_path / "governance/rules.json"
    source = load_rules()
    monkeypatch.setattr(pipeline, "ROOT", tmp_path)
    for replacement in [[], [source[0], source[0]], [{**source[0], "flag": "bad;sql"}],
                        [{**source[0], "weight": 0}], [{**source[0], "severity": "OTHER"}]]:
        path.write_text(json.dumps(replacement))
        with pytest.raises(ValueError):
            load_rules()


def test_spark_parity(snapshot):
    pytest.importorskip("pyspark")
    import shutil

    if shutil.which("java") is None:
        pytest.skip("Java is not installed")
    from command_center.spark_check import compare

    data, out = snapshot
    build(data, out)
    result = compare(data, out)
    assert result["result"] == "PASS"
    assert all(result["checks"].values())
