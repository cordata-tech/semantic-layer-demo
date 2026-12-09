"""Configurations sql and sql_raw: an MCP server that lets an agent read the
warehouse with SQL.

Two tools: list_tables, which shows every table and column the connecting role
can read in the raw, legacy and analytics schemas, and run_sql, which runs one
read-only query. This is what an assistant gets when it is pointed at the
warehouse directly. SLD_DSN names the role, and both roles load.py creates can
read and nothing else: the default `acme_reader` reads all three schemas, the
curated dbt models included; `acme_raw` reads the raw and legacy tables only,
and Postgres itself refuses it the rest. Every call is appended to the JSONL
file named by SLD_LOG.
"""

from __future__ import annotations

import json
import os
from datetime import UTC, datetime

import psycopg
from mcp.server.mcpserver import MCPServer

DSN = os.environ.get("SLD_DSN", "postgresql://acme_reader:acme_reader@127.0.0.1:5433/acme")
MAX_ROWS = 200

server = MCPServer("acme-warehouse-sql")


def _log(tool: str, **fields: object) -> None:
    path = os.environ.get("SLD_LOG")
    if path:
        entry = {
            "at": datetime.now(UTC).isoformat(),
            "run": os.environ.get("SLD_RUN"),
            "server": "sql",
            "tool": tool,
            **fields,
        }
        with open(path, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry, default=str) + "\n")


@server.tool()
def list_tables() -> str:
    """List every table and view in the warehouse, with its columns and types."""
    with psycopg.connect(DSN) as conn:
        rows = conn.execute(
            "select table_schema, table_name, column_name, data_type "
            "from information_schema.columns "
            "where table_schema in ('raw', 'legacy', 'analytics') "
            "order by table_schema, table_name, ordinal_position"
        ).fetchall()
    tables: dict[str, list[str]] = {}
    for schema, table, column, kind in rows:
        tables.setdefault(f"{schema}.{table}", []).append(f"{column} {kind}")
    text = "\n".join(f"{name}({', '.join(cols)})" for name, cols in tables.items())
    _log("list_tables", result=text)
    return text


@server.tool()
def run_sql(sql: str) -> str:
    """Run one read-only SQL query against the Postgres warehouse and return up to 200 rows.

    Args:
        sql: A single SELECT statement in PostgreSQL syntax.
    """
    try:
        with psycopg.connect(DSN) as conn:
            conn.execute("set transaction read only")
            conn.execute("set statement_timeout = '10s'")
            cur = conn.execute(sql)
            header = [d.name for d in cur.description or []]
            rows = cur.fetchmany(MAX_ROWS)
        lines = ["\t".join(header)] + ["\t".join(str(v) for v in row) for row in rows]
        text = "\n".join(lines)
    except psycopg.Error as e:
        text = f"error: {e}"
    _log("run_sql", sql=sql, result=text)
    return text


if __name__ == "__main__":
    server.run()
