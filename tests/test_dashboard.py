from pathlib import Path

from streamlit.testing.v1 import AppTest


def test_dashboard_loads_and_filters():
    root = Path(__file__).resolve().parents[1]
    app = AppTest.from_file(str(root / "app.py"), default_timeout=40).run()
    assert not app.exception
    assert len(app.metric) == 4
    assert len(app.tabs) == 4
    app.selectbox[0].set_value("Sudeste").run()
    assert not app.exception
    app.selectbox[1].set_value("R01").run()
    assert not app.exception
    app.selectbox[2].set_value("Control").run()
    assert not app.exception


def test_missing_snapshot(monkeypatch, tmp_path):
    monkeypatch.setenv("GOVERNANCE_OUTPUT", str(tmp_path / "absent"))
    app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py")).run()
    assert not app.exception
    assert app.error


def test_dashboard_clean_snapshot(monkeypatch, tmp_path):
    import json
    import shutil

    root = Path(__file__).resolve().parents[1]
    target = tmp_path / "artifacts"
    shutil.copytree(root / "artifacts", target)
    # UI branch only; pipeline clean-snapshot behavior is separately tested.
    summary_path = target / "summary.json"
    summary = json.loads(summary_path.read_text())
    summary["quality_gate"] = "PASS"
    summary_path.write_text(json.dumps(summary))
    monkeypatch.setenv("GOVERNANCE_OUTPUT", str(target))
    app = AppTest.from_file(str(root / "app.py")).run()
    assert not app.exception
    assert app.success
