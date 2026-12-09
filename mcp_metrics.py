"""Configurations metrics and metrics_strict: an MCP server that lets an agent
ask the semantic layer.

Two tools: list_metrics, which shows every metric with its definition, owner
and the dimensions it can be grouped by, and query_metric, which asks
MetricFlow for named metrics. MetricFlow generates the SQL from the
definitions in dbt/models/semantic_layer.yml, and the tool returns that SQL
with the result, so where a number came from is part of the answer. The one
piece of SQL the agent writes is query_metric's optional `where` filter, which
MetricFlow inserts into the generated query as raw text; that is why MetricFlow
runs here as acme_reader, which can read the warehouse and change nothing.
Every call is appended to the JSONL file named by SLD_LOG.
"""

from __future__ import annotations

import csv
import json
import os
import subprocess
import sys
import tempfile
from datetime import UTC, datetime
from pathlib import Path

from mcp.server.mcpserver import MCPServer

DBT_DIR = Path(__file__).parent / os.environ.get("SLD_DBT_DIR", "dbt")
MF = str(Path(sys.executable).parent / "mf")
# For an agent connected to two semantic layers at once: a prefix keeps the two
# servers' tool names apart, and the layer's name goes into each description.
PREFIX = os.environ.get("SLD_TOOL_PREFIX", "")
LAYER = os.environ.get("SLD_LAYER", "the semantic layer")
# Both dbt profiles read the user and password from these variables and fall
# back to acme, so dbt build keeps running as the owner. MetricFlow always
# connects as the read-only role load.py creates, whatever the caller's
# environment says.
MF_ENV = {**os.environ, "SLD_DB_USER": "acme_reader", "SLD_DB_PASSWORD": "acme_reader"}

server = MCPServer("acme-semantic-layer")
_dimensions: dict[str, list[str]] = {}


def _log(tool: str, **fields: object) -> None:
    path = os.environ.get("SLD_LOG")
    if path:
        entry = {
            "at": datetime.now(UTC).isoformat(),
            "run": os.environ.get("SLD_RUN"),
            "server": f"metrics:{PREFIX or DBT_DIR.name}",
            "tool": tool,
            **fields,
        }
        with open(path, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry, default=str) + "\n")


def _mf(*args: str) -> subprocess.CompletedProcess[str]:
    # `mf query` takes --quiet to drop its progress spinner; `mf list` rejects it.
    quiet = ["--quiet"] if args[0] == "query" else []
    return subprocess.run([MF, *args, *quiet], cwd=DBT_DIR, env=MF_ENV, capture_output=True, text=True, check=False)


def _metric_dimensions(metric: str) -> list[str]:
    if metric not in _dimensions:
        out = _mf("list", "dimensions", "--metrics", metric).stdout
        _dimensions[metric] = [line.strip("•- ").strip() for line in out.splitlines() if line.strip().startswith("•")]
    return _dimensions[metric]


@server.tool(
    name=f"{PREFIX}list_metrics",
    description=f"List every metric in {LAYER}: name, definition, owner, and the dimensions it can be grouped by.",
)
def list_metrics() -> str:
    """List every metric in the semantic layer: name, definition, owner, and the dimensions it can be grouped by."""
    manifest = json.loads((DBT_DIR / "target" / "semantic_manifest.json").read_text())
    metrics = []
    for m in manifest["metrics"]:
        metrics.append(
            {
                "name": m["name"],
                "label": m.get("label"),
                "description": m.get("description"),
                "owner": ((m.get("config") or {}).get("meta") or {}).get("owner"),
                "group_by": _metric_dimensions(m["name"]),
            }
        )
    text = json.dumps(metrics, indent=2)
    _log("list_metrics", result=text)
    return text


@server.tool(
    name=f"{PREFIX}query_metric",
    description=(
        f"Query one or more metrics from {LAYER} and return the result with the SQL MetricFlow ran. "
        f"metrics: metric names as {PREFIX}list_metrics shows them; group_by: optional dimension names; "
        "where: optional filter in MetricFlow syntax, e.g. \"{{ Dimension('customer__spend_band') }} = 'high'\"."
    ),
)
def query_metric(metrics: list[str], group_by: list[str] | None = None, where: str | None = None) -> str:
    """Query one or more metrics from the semantic layer and return the result with the SQL MetricFlow ran.

    Args:
        metrics: Metric names, as list_metrics shows them.
        group_by: Optional dimension names to group by, as list_metrics shows them.
        where: Optional filter in MetricFlow syntax, e.g. "{{ Dimension('consent_choice__channel') }} = 'email'".
    """
    args = ["query", "--metrics", ",".join(metrics)]
    if group_by:
        args += ["--group-by", ",".join(group_by)]
    if where:
        args += ["--where", where]
    explained = _mf(*args, "--explain")
    sql = explained.stdout.strip()
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "result.csv"
        run = _mf(*args, "--csv", str(out))
        if run.returncode != 0 or not out.exists():
            text = f"error: {(run.stderr or run.stdout).strip()[-2000:]}"
            _log("query_metric", metrics=metrics, group_by=group_by, where=where, result=text)
            return text
        with out.open(newline="") as f:
            rows = list(csv.reader(f))
    table = "\n".join("\t".join(row) for row in rows)
    text = f"{table}\n\n-- SQL generated by MetricFlow from the metric definitions:\n{sql}"
    _log("query_metric", metrics=metrics, group_by=group_by, where=where, sql=sql, result=table)
    return text


if __name__ == "__main__":
    # Look up every metric's dimensions before the first request, so that
    # list_metrics answers at once instead of starting MetricFlow once per
    # metric during an agent's first call. The lookup is cached beside the
    # manifest and redone whenever dbt rebuilds the manifest.
    manifest = DBT_DIR / "target" / "semantic_manifest.json"
    cache = DBT_DIR / "target" / "metric_dimensions.json"
    if cache.exists() and cache.stat().st_mtime > manifest.stat().st_mtime:
        _dimensions.update(json.loads(cache.read_text()))
    else:
        for _m in json.loads(manifest.read_text())["metrics"]:
            _metric_dimensions(_m["name"])
        cache.write_text(json.dumps(_dimensions, indent=2))
    server.run()
