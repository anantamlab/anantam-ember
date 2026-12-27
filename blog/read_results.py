# SPDX-License-Identifier: Apache-2.0
"""Compare the two masked methods using published development totals."""
import csv
from pathlib import Path

with Path(__file__).with_name("ember2-results.csv").open(encoding="utf-8-sig", newline="") as data:
    records = {(r["phase"], r["method"]): r for r in csv.DictReader(data)}

for phase in ("8", "9"):
    ordinary, recovery = [records[phase, method] for method in ("ordinary", "recovery")]
    categories = ["exited", "died", "active"]
    for r in (ordinary, recovery):
        n = int(r["outcomes"])
        assert sum(int(r[k]) for k in categories) == n
        for k, rate in zip(categories, ("exit_rate", "death_rate", "active_rate")):
            assert round(100 * int(r[k]) / n, 2) == float(r[rate])
    assert ordinary["outcomes"] == recovery["outcomes"]
    print(f"Phase {phase} | recovery minus ordinary imitation")
    for k in categories:
        delta = int(recovery[k]) - int(ordinary[k])
        print(f"{k:8} {delta:+4d}  ({100 * delta / n:+.2f} percentage points)")
