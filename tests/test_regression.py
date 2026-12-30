"""Test contract failures, publication guards and native CLI entry points."""
from __future__ import annotations

import json
import runpy
import shutil
from datetime import date
from pathlib import Path

import pandas as pd
import pytest

from command_center import pipeline, spark_check
from command_center.generate import generate


def test_non_key_blank_dimension_rejected(tmp_path):
    data = tmp_path / "data"
    generate(data, 100)
    schools = pd.read_csv(data / "schools.csv")
    schools.loc[0, "school_name"] = ""
    schools.to_csv(data / "schools.csv", index=False)
    with pytest.raises(ValueError, match="blank dimension"):
        pipeline.inputs(data)


@pytest.mark.parametrize(
    ("mutation", "message"),
    [
        ("DELETE FROM fact_enrollment WHERE enrollment_id = "
         "(SELECT min(enrollment_id) FROM fact_enrollment);", "Reconciliation failed"),
        ("UPDATE fact_enrollment SET enrollment_id='M000001';", "Non-unique fact enrollment"),
    ],
)
def test_bad_mart_rejected_before_publication(tmp_path, monkeypatch, mutation, message):
    data, out = tmp_path / "data", tmp_path / "out"
    generate(data, 100)
    root = tmp_path / "ruleset"
    shutil.copytree(pipeline.ROOT / "sql", root / "sql")
    shutil.copytree(pipeline.ROOT / "governance", root / "governance")
    monkeypatch.setattr(pipeline, "ROOT", root)
    # A previously published correct snapshot must survive an invalid replacement.
    previous = pipeline.build(data, out)
    sql = root / "sql/02_marts.sql"
    sql.write_text(sql.read_text() + "\n" + mutation)
    with pytest.raises(RuntimeError, match=message):
        pipeline.build(data, out)
    assert json.loads((out / "summary.json").read_text()) == previous


def test_cli_entrypoint(tmp_path, monkeypatch, capsys):
    data, out = tmp_path / "data", tmp_path / "out"
    monkeypatch.setattr("sys.argv", [
        "cli", "--generate", "--rows", "100", "--seed", "43",
        "--data", str(data), "--out", str(out),
    ])
    runpy.run_path(str(Path(pipeline.__file__).with_name("cli.py")), run_name="__main__")
    assert json.loads(capsys.readouterr().out) == json.loads((out / "summary.json").read_text())


def test_spark_rejects_wrong_snapshot_date(tmp_path):
    pytest.importorskip("pyspark")
    data, out = tmp_path / "data", tmp_path / "out"
    generate(data, 100)
    pipeline.build(data, out)
    with pytest.raises(ValueError, match="Different snapshot date"):
        spark_check.compare(data, out, date(2026, 2, 1))


def test_spark_native_cli(tmp_path, monkeypatch, capsys):
    pytest.importorskip("pyspark")
    if not shutil.which("java"):
        pytest.skip("Java is not installed")
    data, out = tmp_path / "data", tmp_path / "out"
    generate(data, 100)
    pipeline.build(data, out)
    monkeypatch.setattr("sys.argv", ["spark_check", "--data", str(data), "--out", str(out)])
    runpy.run_path(str(Path(spark_check.__file__)), run_name="__main__")
    report = json.loads((out / "spark_parity.json").read_text())
    assert json.loads(capsys.readouterr().out) == report
    assert report["result"] == "PASS" and all(report["checks"].values())


def test_spark_cli_returns_failure_for_parity_mismatch(tmp_path, monkeypatch, capsys):
    output = tmp_path / "out"
    output.mkdir()
    report = {"result": "FAIL", "checks": {"raw_rows": False}}
    monkeypatch.setattr(spark_check, "compare", lambda *_: report)
    monkeypatch.setattr("sys.argv", ["spark_check", "--out", str(output)])
    with pytest.raises(SystemExit) as exc:
        spark_check.main()
    assert exc.value.code == 1
    assert json.loads(capsys.readouterr().out) == report
    assert json.loads((output / "spark_parity.json").read_text()) == report
