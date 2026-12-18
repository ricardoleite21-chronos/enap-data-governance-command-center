"""Reproducible DuckDB ETL, quarantine and quality evidence."""
from __future__ import annotations

import hashlib
import json
import re
import tempfile
from datetime import date
from pathlib import Path

import duckdb
import pandas as pd

from command_center.generate import COLUMNS

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_AS_OF = date(2026, 1, 15)
DIMENSIONS = {
    "schools.csv": ("dim_school", ["school_id", "school_name", "region"]),
    "courses.csv": ("dim_course", ["course_id", "course_name", "workload_hours"]),
}


def load_rules() -> list[dict]:
    rules = json.loads((ROOT / "governance/rules.json").read_text(encoding="utf-8"))
    ids = [r["id"] for r in rules]
    if len(ids) != len(set(ids)) or not rules:
        raise ValueError("Rule IDs must be unique")
    for rule in rules:
        if not re.fullmatch(r"[a-z_]+", rule["flag"]) or rule["severity"] not in {"BLOCK", "WARN"}:
            raise ValueError("Invalid rule configuration")
        if (not isinstance(rule["weight"], int) or rule["weight"] <= 0
                or not 0 <= rule["threshold_pct"] <= 100):
            raise ValueError("Invalid weight or threshold")
    return rules


def read_contract(path: Path, columns: list[str], key: str) -> pd.DataFrame:
    frame = pd.read_csv(path, dtype=str, keep_default_na=False)
    if list(frame.columns) != columns:
        raise ValueError(f"{path.name}: incompatible schema")
    if frame.empty or frame[key].str.strip().eq("").any() or frame[key].duplicated().any():
        raise ValueError(f"{path.name}: empty data or invalid source key")
    return frame


def inputs(data: Path) -> tuple[pd.DataFrame, dict[str, pd.DataFrame]]:
    enrollment = read_contract(data / "enrollments.csv", COLUMNS, "row_id")
    dimensions = {}
    for filename, (table, columns) in DIMENSIONS.items():
        frame = read_contract(data / filename, columns, columns[0])
        if frame.apply(lambda col: col.str.strip().eq("")).any().any():
            raise ValueError(f"{filename}: blank dimension value")
        if "workload_hours" in frame:
            hours = pd.to_numeric(frame["workload_hours"], errors="coerce")
            if hours.isna().any() or (hours <= 0).any() or (hours % 1 != 0).any():
                raise ValueError("Invalid course workload")
            frame["workload_hours"] = hours.astype("int64")
        dimensions[table] = frame
    return enrollment, dimensions


def quality_summary(metrics: list[dict]) -> float:
    """Weighted pass opportunity ratio, including WARN rules."""
    numerator = sum(r["passed"] * r["weight"] for r in metrics)
    denominator = sum(r["evaluated"] * r["weight"] for r in metrics)
    if not denominator:
        raise ValueError("No quality opportunities")
    return round(100 * numerator / denominator, 2)


def build(data: Path, out: Path, as_of: date = DEFAULT_AS_OF) -> dict:
    if data.resolve() == out.resolve():
        raise ValueError("Use separate source and output directories")
    raw, dimensions = inputs(data)
    rules = load_rules()
    # Hash source bytes plus rules, SQL and as-of date; stable for identical snapshot.
    digest = hashlib.sha256()
    for path in [data / "enrollments.csv", data / "schools.csv", data / "courses.csv",
                 ROOT / "governance/rules.json", ROOT / "sql/01_validate.sql", ROOT / "sql/02_marts.sql"]:
        digest.update(path.name.encode())
        digest.update(path.read_bytes())
    digest.update(as_of.isoformat().encode())
    run_id = digest.hexdigest()
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out) as tmp:
        stage = Path(tmp)
        with duckdb.connect(str(stage / "governance.duckdb")) as db:
            db.register("source_df", raw)
            db.execute("CREATE TABLE raw_enrollments AS SELECT * FROM source_df")
            for table, frame in dimensions.items():
                db.register("dim_df", frame)
                db.execute(f"CREATE TABLE {table} AS SELECT * FROM dim_df")
                db.unregister("dim_df")
            db.execute("CREATE TABLE snapshot(as_of DATE, run_id VARCHAR)")
            db.execute("INSERT INTO snapshot VALUES (?, ?)", [as_of, run_id])
            db.execute((ROOT / "sql/01_validate.sql").read_text())
            db.execute("CREATE TABLE violations(row_id VARCHAR, rule_id VARCHAR, severity VARCHAR)")
            metrics = []
            total = len(raw)
            for rule in rules:
                db.execute(
                    f"INSERT INTO violations SELECT row_id, ?, ? FROM assessment WHERE NOT {rule['flag']}",
                    [rule["id"], rule["severity"]],
                )
                failed = db.execute("SELECT count(*) FROM violations WHERE rule_id = ?", [rule["id"]]).fetchone()[0]
                passed = total - failed
                pass_pct = 100 * passed / total
                metrics.append({**rule, "evaluated": total, "passed": passed, "failed": failed,
                                "pass_pct": round(pass_pct, 2),
                                "meets_target": pass_pct >= rule["threshold_pct"]})
            db.execute((ROOT / "sql/02_marts.sql").read_text())
            accepted = db.execute("SELECT count(*) FROM fact_enrollment").fetchone()[0]
            rejected = db.execute("SELECT count(*) FROM quarantine").fetchone()[0]
            warning = db.execute("SELECT count(*) FROM fact_enrollment WHERE freshness_warning").fetchone()[0]
            if accepted + rejected != total:
                raise RuntimeError("Reconciliation failed")
            if db.execute("SELECT count(DISTINCT enrollment_id) FROM fact_enrollment").fetchone()[0] != accepted:
                raise RuntimeError("Non-unique fact enrollment")
            report = {
                "run_id": run_id,
                "as_of": as_of.isoformat(),
                "source": "synthetic",
                "raw_rows": total,
                "accepted_rows": accepted,
                "quarantined_rows": rejected,
                "accepted_with_freshness_warning": warning,
                "acceptance_pct": round(100 * accepted / total, 2),
                "weighted_quality_pct": quality_summary(metrics),
                "rules_meeting_target": sum(r["meets_target"] for r in metrics),
                "total_rules": len(rules),
                "total_violations": sum(r["failed"] for r in metrics),
            }
            report["quality_gate"] = "PASS" if all(r["meets_target"] for r in metrics) else "REVIEW"
            pd.DataFrame(metrics).to_csv(stage / "rule_metrics.csv", index=False)
            for table, order in [("mart_school", "school_id"), ("mart_region", "region"),
                                 ("quarantine", "row_id"), ("violations", "row_id, rule_id")]:
                db.execute(f"SELECT * FROM {table} ORDER BY {order}").df().to_csv(
                    stage / f"{table}.csv", index=False
                )
            db.execute("CHECKPOINT")
        (stage / "summary.json").write_text(json.dumps(report, indent=2) + "\n")
        # Publish summary last; snapshot is regenerated in full, not appended.
        for path in sorted(stage.iterdir(), key=lambda p: (p.name == "summary.json", p.name)):
            path.replace(out / path.name)
    return report
