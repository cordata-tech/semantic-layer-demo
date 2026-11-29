# Security

## Reporting

Report a vulnerability to privacy@cordata.tech or through a private security
advisory on this repository. We acknowledge a report within three working
days. The current state of `main` is the only supported version.

## What the code can reach

This is a test setup that runs on a laptop against a Postgres container with
fictitious data, and it is not built to be pointed at a real warehouse.

- **The SQL server is read-only only as far as a transaction setting goes.**
  `run_sql` in `mcp_sql.py` opens each query with `set transaction read only`
  and a ten-second statement timeout, and returns at most 200 rows. In the
  `sql` configuration it connects as `acme`, the user `compose.yaml` creates and
  therefore the database's owner, so the guard is a session setting rather than
  a missing permission: a query string that ends the read-only transaction is
  not stopped by a grant. The `sql_raw` configuration connects as `acme_raw`,
  which `load.py` grants `SELECT` on the `raw` and `legacy` schemas and nothing
  else.
- **The metrics server writes no SQL of its own.** `mcp_metrics.py` runs
  `mf query` and `mf list` in the dbt project directories, and MetricFlow
  generates the SQL from the definitions in the semantic layer.
- **The agents call Anthropic's API** with the key in `.env`, which is
  git-ignored, and the run logs in `runs/` hold every message and tool result
  but no key.

## In scope

A way for an agent's tool call to change the database or read outside the
schemas its configuration names, a way for the key to reach a log or a commit,
and anything in the scripts that runs input as code.

## Out of scope

Running the demo against a database other than its own container, and the
answers the agents give, which are the subject of the test rather than a defect
in it.
