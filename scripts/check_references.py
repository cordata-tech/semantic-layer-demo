"""Recompute grade.py's reference values and compare them with the ones the baseline run stored.

SQL only, no Anthropic API call. Run from the repository root with the warehouse
loaded and both dbt projects built: uv run python scripts/check_references.py
Exits 1 if any value differs, so a change to load.py, the roles or the models
that would move a number the posts cite shows up before anyone reruns the agents.
"""

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
# grade imports the Anthropic client class; nothing here calls it.
import grade

stored = json.loads((REPO / "runs/20261129T144943Z/references.json").read_text())
fresh = json.loads(json.dumps({"baseline": grade.references(100)}, default=str))
differ = 0
for scenario, values in stored.items():
    now = fresh.get(scenario, fresh["baseline"])
    for key, value in values.items():
        if now.get(key) == value:
            print(f"same     {scenario} {key}")
        else:
            differ += 1
            print(f"DIFFERS  {scenario} {key}: stored {value!r}, now {now.get(key)!r}")
sys.exit(1 if differ else 0)
