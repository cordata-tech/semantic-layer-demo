# Security

## Reporting

Report a vulnerability to privacy@cordata.tech or through a private security
advisory on this repository. We acknowledge a report within three working
days. The current state of `main` is the only supported version.

## What the code can reach

This is a test setup that runs on a laptop against a Postgres container with
fictitious data, and it is not built to be pointed at a real warehouse.

- **Every agent's tools connect as a role that can read and change nothing.**
  `load.py` creates `acme_reader` with `USAGE` and `SELECT` on the `raw`,
  `legacy`, `analytics` and `bi` schemas. It grants these through default
  privileges for `acme` as well, so the tables `dbt build` drops and recreates
  stay readable without running `load.py` again. It also takes
  the right to create temporary tables away from every role except the
  database's owner, and starts every `acme_reader` session in a read-only
  transaction, though the missing grants are the boundary and the setting is
  not. `acme`, the user `compose.yaml` creates and the postgres image makes a
  superuser, is used only by `load.py`, `dbt build` and `grade.py`, which no
  agent reaches.
- **The SQL server adds a transaction setting on top of the grants.** `run_sql`
  in `mcp_sql.py` opens each query with `set transaction read only` and a
  ten-second statement timeout, and returns at most 200 rows. The `sql`
  configuration connects as `acme_reader`, so a query string that ends the
  read-only transaction still meets a role without write grants. The `sql_raw`
  configuration connects as `acme_raw`, which `load.py` grants `SELECT` on the
  `raw` and `legacy` schemas and nothing else. The runs already in `runs/`
  connected `sql` as `acme`, where the transaction setting was the only guard;
  every `run_sql` call they record begins with `select` or `with`.
- **The metrics server passes one piece of agent-written SQL to the database.**
  `mcp_metrics.py` runs `mf query` and `mf list` in the dbt project directories,
  and MetricFlow generates the SQL from the definitions in the semantic layer,
  apart from `query_metric`'s optional `where` filter: MetricFlow renders the
  filter's Jinja in a sandbox and inserts the result into the generated query as
  raw SQL. `mcp_metrics.py` runs MetricFlow as `acme_reader`, so a filter can
  read any table in the four schemas, including ones the semantic layer does not
  model, and cannot change any of them. That reach is a known limit of the
  `metrics` configurations. The runs already in `runs/` ran MetricFlow as
  `acme`.
- **`scripts/verify_reader_role.sh` checks the three points above** against a
  running warehouse, with no API call: the reads that must work, the writes
  that must be refused, MetricFlow as `acme_reader`, and the filter's read
  access to a table the semantic layer does not model.
- **The agents call Anthropic's API** with the key in `.env`, which is
  git-ignored, and the run logs in `runs/` hold every message and tool result
  but no key.

## In scope

A way for an agent's tool call to change the database, a way for the
`sql_raw` agent to read outside `raw` and `legacy` or for any agent to read
outside the four schemas, a way for the key to reach a log or a commit, and
anything in the scripts that runs input as code. The `metrics` filter's read
access to all four schemas, described above, is a known limit rather than a
finding.

## Out of scope

Running the demo against a database other than its own container, and the
answers the agents give, which are the subject of the test rather than a defect
in it.
