"""Generate deterministic, entirely fictional school enrollment data."""
from __future__ import annotations

import random
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

SCHOOLS = [
    ("E001", "Horizonte", "Norte"),
    ("E002", "Veredas", "Nordeste"),
    ("E003", "Ponte Nova", "Centro-Oeste"),
    ("E004", "Navegar", "Sudeste"),
    ("E005", "Campos", "Sul"),
    ("E006", "Aurora", "Sudeste"),
]
COURSES = [
    ("C01", "Ciência de Dados", 120),
    ("C02", "Gestão Pública", 80),
    ("C03", "Informática", 100),
    ("C04", "Administração", 60),
]
COLUMNS = [
    "row_id", "enrollment_id", "student_id", "school_id", "course_id",
    "enrolled_at", "updated_at", "status", "hours_completed",
]


def generate(destination: Path, n: int = 1500, seed: int = 42) -> dict[str, int]:
    """Recreate a fixed fictional snapshot; 100 or more records required."""
    if n < 100:
        raise ValueError("n must be at least 100")
    destination.mkdir(parents=True, exist_ok=True)
    rng = random.Random(seed)
    pd.DataFrame(SCHOOLS, columns=["school_id", "school_name", "region"]).to_csv(
        destination / "schools.csv", index=False
    )
    pd.DataFrame(COURSES, columns=["course_id", "course_name", "workload_hours"]).to_csv(
        destination / "courses.csv", index=False
    )
    rows = []
    for i in range(1, n + 1):
        school = rng.choice(SCHOOLS)
        course = rng.choice(COURSES)
        enrollment = date(2025, 1, 1) + timedelta(days=rng.randrange(300))
        status = rng.choices(["ACTIVE", "COMPLETED", "WITHDRAWN"], [45, 45, 10])[0]
        hours = course[2] if status == "COMPLETED" else rng.randrange(course[2])
        row = dict(zip(COLUMNS, [
            f"R{i:06d}", f"M{i:06d}", f"S{rng.randint(1, max(50, n // 2)):06d}",
            school[0], course[0], enrollment.isoformat(),
            (date(2026, 1, 1) + timedelta(days=rng.randrange(14))).isoformat(),
            status, str(hours),
        ], strict=True))
        # Independent deterministic fault injection; overlaps are intentional.
        if i % 43 == 0:
            row["student_id"] = ""
        if i % 61 == 0:
            row["school_id"] = "UNKNOWN"
        if i % 79 == 0:
            row["course_id"] = "UNKNOWN"
        if i % 53 == 0:
            row["status"] = "INVALID"
        if i % 67 == 0:
            row["hours_completed"] = "-5"
        if i % 71 == 0:
            row["enrolled_at"] = "bad-date"
        if i % 89 == 0:
            row["updated_at"] = "2026-02-10"
        if i % 37 == 0:
            row["updated_at"] = "2025-10-01"
        rows.append(row)
    # Replicate already-valid business keys with new source IDs.
    for i in range(0, n, 100):
        duplicate = rows[i].copy()
        duplicate["row_id"] = f"R{n + i + 1:06d}"
        rows.append(duplicate)
    pd.DataFrame(rows, columns=COLUMNS).to_csv(destination / "enrollments.csv", index=False)
    return {"enrollments": len(rows), "schools": len(SCHOOLS), "courses": len(COURSES)}
