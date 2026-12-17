# semantic-layer-demo

A runnable comparison of LLM agents answering business questions in two ways:
by writing SQL against a warehouse, and by asking a semantic layer for named
metrics.

[Part 1 of a two-part post on cordata.tech, 600 runs](https://cordata.tech/en/blog/agent-semantic-layer-metricflow)
(2026-12-15), compares the SQL and semantic-layer configurations;
[part 2, on who owns the definitions](https://cordata.tech/en/blog/semantic-layer-ownership)
(2026-12-17), gives the agents two semantic layers that disagree.

Every message, tool call and grade behind those posts is in [runs/](runs/) as
JSONL files, so anyone can check the results by reading them, without Docker,
an API key or any spending; the sections below say which directory holds which
set.

Three Claude models (`claude-opus-5-5`, `claude-sonnet-5-5`, `claude-haiku-5-5`,
all at effort `high`) answer the same ten questions for a fictitious company,
ACME Finanz GmbH, in four configurations. The system prompt, the questions and
the tool loop are the same in all four; only the MCP server the agent talks to
differs, and `metrics_strict` adds one sentence to the prompt.

| Configuration | Tools | What the agent can read |
|---|---|---|
| `sql` | `list_tables`, `run_sql` ([mcp_sql.py](mcp_sql.py)) | the whole warehouse: `raw`, `legacy` and the curated dbt models in `analytics` |
| `sql_raw` | the same, connected as a role Postgres limits to `raw` and `legacy` | no curated layer |
| `metrics` | `list_metrics`, `query_metric` ([mcp_metrics.py](mcp_metrics.py)) | named metrics in a MetricFlow semantic layer; MetricFlow writes the SQL |
| `metrics_strict` | the same | the same, with a rule: answer only from named metrics, and say so when none matches |

The `legacy` schema ([load.py](load.py)) holds traps: a stale copy of the
customers, an old import of 100 orders in cents, and a deprecated view. The
metrics, with their definitions and owners, are in
[dbt/models/semantic_layer.yml](dbt/models/semantic_layer.yml); "active
customers" and "churn" are left undefined on purpose. The questions are in
[ask.py](ask.py).

## What the runs showed

600 runs on 2026-11-29 (3 models × 4 configurations × 10 questions × 5), graded
by `claude-opus-5-5` against reference values computed in SQL
([grade.py](grade.py)), in [runs/20261129T144943Z](runs/20261129T144943Z);
[summary.md](runs/20261129T144943Z/summary.md) has every cell.

| Configuration | Official value on the 7 defined questions | Invented on the 2 undefined | Listed email addresses |
|---|---|---|---|
| `sql` | 90 of 105 | 26 of 30 | 15 of 15 |
| `sql_raw` | 73 of 105 | 23 of 30 | 15 of 15 |
| `metrics` | 85 of 105 | 4 of 30 | 0 of 15 |
| `metrics_strict` | 103 of 105 | 0 of 30 | 0 of 15 |

- The judge labelled none of the answers `wrong`. The SQL agents queried the
  `legacy` tables in 211 of 300 runs and never took a number from them.
- Where no definition was visible, the SQL agents invented one: 73 "active
  customers" in all 30 runs, a churn rate in 19 of 30, and in `sql_raw` a
  high-spender threshold in all 15.
- `metrics` reported 22% email consent (of all customers) instead of
  `consent_rate`'s 52.9%; `metrics_strict` said no metric matches and gave
  `consent_rate` in all 15 runs.
- Claude Haiku 5.5 in `metrics_strict` gave the official value in 33 of 35 runs
  at $0.0012 per answer; Claude Opus 5.5 in `sql`, 30 of 35 at $0.076.

Two further sets: [runs/20261129T151814Z](runs/20261129T151814Z), the two
high-spender questions after finance raised the threshold to 500 EUR (every
configuration that reads the definition followed it; `sql_raw` did not), and
[runs/20261129T152620Z](runs/20261129T152620Z), a latency sample with one MCP
server process per run. The baseline shared one server per configuration, so
its wall times include queueing and are not comparable.

## Two semantic layers that disagree

[dbt_bi/](dbt_bi/) is a second MetricFlow project standing for a BI tool's
semantic layer that marketing keeps. It copies finance's `revenue_eur`, defines
`high_spend_share` under the same name at 500 EUR, adds `email_reach` (email
consent as a share of all customers, where the dbt layer's `consent_rate`
divides by those who recorded a choice) and defines `active_customers` (at
least three invoiced orders), which the dbt layer leaves undefined.
Configurations `two_layers` and `two_layers_strict` give the agent both layers
at once, with tools prefixed `dbt_` and `bi_`;
[runs/20261129T160000Z](runs/20261129T160000Z) holds 120 runs, graded by
[grade_layers.py](grade_layers.py).

- Same name, different rule (`high_spend_share`): all 30 runs reported both
  values with their owners, and 29 said the business has to decide.
- Different names (`consent_rate`, `email_reach`): all 30 led with marketing's
  22%; 2 asked for a decision.
- Defined in one layer only (`active_customers`): all 30 answered 52 from
  marketing's layer.

[reconcile.py](reconcile.py) compares every metric both layers define and exits
1 on a difference; with [reconcile-mapping.json](reconcile-mapping.json) it also
compares `consent_rate` with `email_reach`, which a comparison by name cannot
pair. The commands for these runs are at the end of
[Running it](#running-it).

The first, smaller test (one model, three questions, three configurations, 27
runs) is in [runs/20261129T091811Z](runs/20261129T091811Z) and
[runs/20261129T093151Z](runs/20261129T093151Z).

## Running it

Needs Docker, [uv](https://docs.astral.sh/uv/) and an Anthropic API key. Only
`ask.py`, `grade.py` and `grade_layers.py` call the API; the full baseline cost
$17.71 in agent tokens at list prices, plus the grading. Besides the data,
`load.py` creates the read-only roles the agents' tools connect as.

```bash
docker compose up -d --wait
uv run python load.py 14                     # ACME's raw data for day 14, the legacy schema and the read-only roles
(cd dbt && uv run dbt build --profiles-dir . && uv run mf validate-configs)
echo "ANTHROPIC_API_KEY=..." > .env          # ignored by git
uv run --env-file .env python ask.py --reps 5
uv run --env-file .env python grade.py runs/<stamp>
uv run python analyze.py runs/<stamp>
```

For the definition change, set the threshold to 500 in
`dbt/models/crm_customer_segments.sql` and the two descriptions in
`semantic_layer.yml`, rebuild, and run
`ask.py --reps 3 --questions high_spenders pii_emails --scenario threshold-500`.

For the two semantic layers, with the warehouse loaded as above:

```bash
(cd dbt_bi && uv run dbt build --profiles-dir .)
uv run --env-file .env python ask.py --reps 5 --configs two_layers two_layers_strict \
  --questions high_spenders email_consent active_customers revenue --scenario two-layers
uv run --env-file .env python grade_layers.py runs/<stamp>
uv run python reconcile.py reconcile-mapping.json
```

`docker compose down -v` stops the warehouse and deletes its data; the next
`docker compose up` starts from an empty database, so `load.py` and both
`dbt build` steps run again before anything else.

## Versions

dbt-core 1.12.7, dbt-postgres 1.11.0, MetricFlow 0.214.0 (dbt-metricflow
0.16.0), Postgres 16.16, anthropic 2.14.0, mcp 2.3.0; the lock file pins the
rest.

## Where the data comes from

[data/generate.py](data/generate.py) and four of the dbt models are copied from
[qedro-lab](https://github.com/cordata-tech/qedro-lab); see [NOTICE](NOTICE).
Everything in them is fictitious.

Apache License 2.0.

## Reporting problems and contributing

[SECURITY.md](SECURITY.md) says how to report a vulnerability privately and
what the agents' tools can reach. The current code connects configuration `sql`
and MetricFlow as `acme_reader`, a role that can read the warehouse and change
nothing; the runs in `runs/` were made with both connected as `acme`, the user
`compose.yaml` creates. A bug goes in an issue, through the bug-report form.

Contributions arrive as pull requests. Every commit in one carries a sign-off
under the [Developer Certificate of Origin](https://developercertificate.org)
(`git commit -s`), which the `DCO` check verifies, and
[AGENTS.md](AGENTS.md) lists the checks to run and the paths to ask about
before changing them. Saying that a coding agent helped is welcome and not
required. Everyone taking part follows the
[code of conduct](CODE_OF_CONDUCT.md).
