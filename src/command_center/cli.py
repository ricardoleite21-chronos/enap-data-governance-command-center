"""Run from project root: python -m command_center.cli."""
import argparse
import json
from datetime import date
from pathlib import Path

from command_center.generate import generate
from command_center.pipeline import DEFAULT_AS_OF, build


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=Path("data"))
    parser.add_argument("--out", type=Path, default=Path("output"))
    parser.add_argument("--as-of", type=date.fromisoformat, default=DEFAULT_AS_OF)
    parser.add_argument("--generate", action="store_true", help="Regenerate fictional input CSVs")
    parser.add_argument("--rows", type=int, default=1500)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--enforce-gate", action="store_true", help="Exit 2 if a rule misses its target")
    args = parser.parse_args()
    if args.generate:
        generate(args.data, args.rows, args.seed)
    report = build(args.data, args.out, args.as_of)
    print(json.dumps(report, indent=2))
    if args.enforce_gate and report["quality_gate"] != "PASS":
        raise SystemExit(2)


if __name__ == "__main__":
    main()
