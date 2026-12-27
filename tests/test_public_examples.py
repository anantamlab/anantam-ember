"""Keep the interactive README consistent with the synthetic observation."""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def view(*options):
    return subprocess.run(
        [sys.executable, str(ROOT / "examples/view.py"), *options],
        check=True, capture_output=True, text=True,
    ).stdout


def test_readme_choices_match_the_observer():
    near = view("--radius", "2")
    assert "..E..\n#....\n#.@P.\n.....\n....E" in near
    assert "NEXT north=floor south=floor east=person west=floor" in near
    assert "ROUTE goal=exit steps_left stay=2 north=1 south=3 east=3 west=3" in near
    assert "EXITS none\nROUTE goal=explore" in view("--radius", "1")
    other = view("--radius", "2", "--person", "P2", "--no-hints")
    assert "west=person" in other and "ROUTE" not in other


def test_report_totals_and_utility():
    report = json.loads((ROOT / "examples/results.json").read_text(encoding="utf-8"))
    assert report["count"] == 32 and report["split"] == "report"
    for arm in report["arms"].values():
        e, c, u = (arm[k] for k in ("evacuated", "casualties", "unresolved"))
        assert e + c + u == arm["people"] == 352
        assert arm["utility"] == (e - 2 * c - 0.75 * u) / arm["people"]
        assert sum(n for k, n in arm["movements"].items() if k.startswith("blocked_")) == arm["blocked"]
