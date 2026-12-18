.PHONY: run test dashboard spark lint verify
export PYTHONPATH := src
run:
	python -m command_center.cli --generate
test:
	python -m pytest --cov=command_center --cov=app --cov-report=term-missing
dashboard:
	python -m streamlit run app.py
spark:
	python -m command_center.spark_check
lint:
	python -m ruff check .
verify:
	python scripts/verify_snapshot.py
