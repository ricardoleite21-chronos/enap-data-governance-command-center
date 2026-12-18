#!/usr/bin/env bash
# Same functional validations as the GitHub job, without a hosted runner.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
export PYTHONPATH="src${PYTHONPATH:+:$PYTHONPATH}"
export SPARK_LOCAL_IP="${SPARK_LOCAL_IP:-127.0.0.1}"
python -m ruff check .
python -m command_center.cli --generate --out output
python scripts/verify_snapshot.py
python -m command_center.spark_check
python -m pytest --cov=command_center --cov=app --cov-report=term-missing
