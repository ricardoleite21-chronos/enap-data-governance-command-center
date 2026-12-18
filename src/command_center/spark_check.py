"""Independent native Spark parity check for the DuckDB rule engine."""
from __future__ import annotations

import argparse
import json
import os
from datetime import date
from pathlib import Path

import pandas as pd

from command_center.pipeline import DEFAULT_AS_OF, inputs, load_rules


def compare(data: Path, output: Path, as_of: date = DEFAULT_AS_OF) -> dict:
    from pyspark.sql import SparkSession, Window
    from pyspark.sql import functions as F

    os.environ.setdefault("SPARK_LOCAL_IP", "127.0.0.1")
    raw, dimensions = inputs(data)
    expected = json.loads((output / "summary.json").read_text())
    if expected["as_of"] != as_of.isoformat():
        raise ValueError("Different snapshot date")
    spark = (SparkSession.builder.master("local[2]").appName("GovernanceParity")
             .config("spark.ui.enabled", "false")
             .config("spark.sql.shuffle.partitions", "2")
             .config("spark.driver.bindAddress", "127.0.0.1")
             .config("spark.driver.host", "127.0.0.1")
             .getOrCreate())
    try:
        spark.sparkContext.setLogLevel("ERROR")
        enrollments = spark.createDataFrame(raw)
        schools = spark.createDataFrame(dimensions["dim_school"])
        courses = spark.createDataFrame(dimensions["dim_course"])
        frame = (enrollments.join(schools, "school_id", "left").join(courses, "course_id", "left")
                 .withColumn("occurrence", F.row_number().over(
                     Window.partitionBy("enrollment_id").orderBy("row_id")))
                 .withColumn("start_date", F.expr("try_cast(enrolled_at as date)"))
                 .withColumn("update_date", F.expr("try_cast(updated_at as date)"))
                 .withColumn("hours", F.expr("try_cast(hours_completed as int)")))
        required = F.lit(True)
        for column in ["enrollment_id", "student_id", "school_id", "course_id", "enrolled_at",
                       "updated_at", "status", "hours_completed"]:
            required = required & (F.length(F.trim(F.col(column))) > 0)
        ref = F.lit(as_of.isoformat()).cast("date")
        predicates = {
            "required_ok": required,
            "unique_ok": F.col("occurrence") == 1,
            "id_ok": F.col("enrollment_id").rlike("^M[0-9]{6}$") & F.col("student_id").rlike("^S[0-9]{6}$"),
            "school_ok": F.col("school_name").isNotNull(),
            "course_ok": F.col("course_name").isNotNull(),
            "status_ok": F.col("status").isin("ACTIVE", "COMPLETED", "WITHDRAWN"),
            "hours_ok": (F.col("hours_completed").rlike("^[0-9]+$")
                         & F.col("hours").between(F.lit(0), F.col("workload_hours"))
                         & ((F.col("status") != "COMPLETED") | (F.col("hours") == F.col("workload_hours")))),
            "dates_ok": (F.col("enrolled_at").rlike("^[0-9]{4}-[0-9]{2}-[0-9]{2}$")
                         & F.col("updated_at").rlike("^[0-9]{4}-[0-9]{2}-[0-9]{2}$")
                         & (F.col("start_date") <= F.col("update_date")) & (F.col("update_date") <= ref)),
            "fresh_ok": F.datediff(ref, F.col("update_date")).between(0, 30),
        }
        for flag, predicate in predicates.items():
            frame = frame.withColumn(flag, F.coalesce(predicate, F.lit(False)))
        rules = load_rules()
        accept = F.lit(True)
        for rule in rules:
            if rule["severity"] == "BLOCK":
                accept = accept & F.col(rule["flag"])
        frame = frame.withColumn("accepted", accept)
        # Compute independent row-level results, then compare every rule failure.
        results = frame.select("row_id", "accepted", *predicates).collect()
        failures = {(r["row_id"], rule["id"]) for r in results for rule in rules if not r[rule["flag"]]}
        recorded = pd.read_csv(output / "violations.csv", dtype=str)
        duck_failures = set(zip(recorded["row_id"], recorded["rule_id"], strict=True))
        rejected = {r["row_id"] for r in results if not r["accepted"]}
        actual_warning = sum(r["accepted"] and not r["fresh_ok"] for r in results)
        duck_rejected = set(pd.read_csv(output / "quarantine.csv", dtype=str)["row_id"])
        checks = {
            "raw_rows": len(results) == expected["raw_rows"],
            "accepted_rows": len(results) - len(rejected) == expected["accepted_rows"],
            "quarantine_row_ids": rejected == duck_rejected,
            "rule_violations_row_ids": failures == duck_failures,
            "accepted_freshness_warnings": actual_warning == expected["accepted_with_freshness_warning"],
        }
        return {"engine": "Apache Spark local[2]", "spark_version": spark.version,
                "snapshot": expected["run_id"], "rows_compared": len(results),
                "violations_compared": len(failures), "checks": checks,
                "result": "PASS" if all(checks.values()) else "FAIL"}
    finally:
        spark.stop()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=Path("data"))
    parser.add_argument("--out", type=Path, default=Path("output"))
    parser.add_argument("--as-of", type=date.fromisoformat, default=DEFAULT_AS_OF)
    args = parser.parse_args()
    report = compare(args.data, args.out, args.as_of)
    result = json.dumps(report, indent=2)
    (args.out / "spark_parity.json").write_text(result + "\n")
    print(result)
    if report["result"] != "PASS":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
