"""Ensure published demonstration reports match a fresh local pipeline run."""
from pathlib import Path

root = Path(__file__).resolve().parents[1]
for path in sorted((root / "artifacts").iterdir()):
    if path.suffix in {".csv", ".json"}:
        candidate = root / "output" / path.name
        if candidate.read_bytes() != path.read_bytes():
            raise SystemExit(f"Snapshot differs: {path.name}")
        print(f"MATCH {path.name}")
