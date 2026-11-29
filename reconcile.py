"""Compares the metrics two semantic layers both define, and fails on a difference.

The check a team running several semantic layers can schedule: for every metric
name that appears in both the data team's dbt layer (dbt/) and the BI tool's
layer (dbt_bi/), query it in each and compare the values and the owners. An
optional mapping file names metrics that mean the same thing under different
names, which a comparison by name cannot find.

Usage: uv run python reconcile.py [mapping.json]
Exit status 1 when any pair differs.
"""

from __future__ import annotations

import csv
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).parent
MF = str(Path(sys.executable).parent / "mf")
LAYERS = {"dbt": HERE / "dbt", "bi": HERE / "dbt_bi"}


def metrics(layer: Path) -> dict[str, dict]:
    manifest = json.loads((layer / "target" / "semantic_manifest.json").read_text())
    return {m["name"]: m for m in manifest["metrics"]}


def value(layer: Path, metric: str, where: str | None = None) -> float:
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "r.csv"
        args = [MF, "query", "--metrics", metric, "--quiet", "--csv", str(out)]
        if where:
            args += ["--where", where]
        subprocess.run(args, cwd=layer, capture_output=True, text=True, check=True)
        rows = list(csv.reader(out.open()))
    return float(rows[1][-1])


def owner(m: dict) -> str:
    return ((m.get("config") or {}).get("meta") or {}).get("owner") or "-"


def main() -> int:
    dbt, bi = metrics(LAYERS["dbt"]), metrics(LAYERS["bi"])
    pairs = [(name, name, None) for name in sorted(dbt.keys() & bi.keys())]
    if len(sys.argv) > 1:
        for p in json.loads(Path(sys.argv[1]).read_text()):
            pairs.append((p["dbt"], p["bi"], p.get("dbt_where")))
    failed = 0
    print(f"{'dbt metric':<26}{'bi metric':<26}{'dbt':>12}{'bi':>12}  owners")
    for d, b, where in pairs:
        dv, bv = value(LAYERS["dbt"], d, where), value(LAYERS["bi"], b)
        same = abs(dv - bv) < 1e-6
        failed += not same
        print(
            f"{d:<26}{b:<26}{dv:>12.4f}{bv:>12.4f}  {owner(dbt[d])} / {owner(bi[b])}  {'same' if same else 'DIFFERENT'}"
        )
    only = sorted(bi.keys() - dbt.keys() - {b for _, b, _ in pairs})
    if only:
        print(f"defined only in the bi layer: {', '.join(only)}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
