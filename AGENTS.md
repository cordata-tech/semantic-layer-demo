# AGENTS.md

Rules for anyone changing this repository, person or agent. Where this file and
another document disagree, this file wins; `CLAUDE.md` only imports it.

The repository holds the test behind two CORLOG posts on cordata.tech: LLM
agents answering business questions over SQL and over MetricFlow semantic
layers. The scripts, the two semantic layers and the logs in `runs/` are the
evidence those posts cite, so most rules below protect that evidence.

## How a change gets in

The owner commits to `main` directly. Every commit is signed and authored as
the owner. Outside contributions arrive as pull requests once the repository is
public. Every commit in a pull request carries a sign-off under
the Developer Certificate of Origin (https://developercertificate.org), which
`git commit -s` adds and the `DCO` workflow checks against the commit's author.
The person opening a pull request answers for every line in it, whether an
agent helped or not; saying that an agent helped is welcome and not required.

## Checks

Run these before committing; CI runs the same versions.

```bash
uvx ruff@0.17.2 check .
uvx ruff@0.17.2 format --check .
uvx codespell@2.4.3
uv export --no-dev --format requirements-txt -o /tmp/sld-requirements.txt
uvx pip-audit@2.10.1 --require-hashes --disable-pip -r /tmp/sld-requirements.txt
uvx zizmor@1.32.0 .github/workflows
```

With the warehouse running (`docker compose up -d --wait`, then `load.py`), the
semantic layers must also build and validate:

```bash
(cd dbt && uv run dbt build --profiles-dir . && uv run mf validate-configs)
(cd dbt_bi && uv run dbt build --profiles-dir . && uv run mf validate-configs)
```

## Ask before changing these

- **`runs/`.** Each directory is the record of one set of runs that a post
  cites. Ask before adding, removing or rewriting one: "This replaces the
  baseline the post's tables come from; should the post be updated too?"
- **`dbt/models/semantic_layer.yml`, `dbt_bi/models/semantic_layer.yml` and
  the dbt models they read.** A changed definition changes every reference
  value. Ask: "This moves `high_spend_share` from 86.6%; should the runs be
  repeated?"
- **The reference values in `grade.py` and `grade_layers.py`, and the judge's
  instructions.** They decide every label the posts count.
- **The system prompt, the questions and the rule in `ask.py`.** The posts
  quote them.

## Never

- **Never commit `.env` or an API key.** `.env` is git-ignored; the run logs
  were checked for `sk-ant` before the first push, and every new set of runs is
  checked the same way before it is committed.
- **Never edit a run log by hand.** A wrong result is fixed by changing the
  code and running again, and the old directory is removed or kept as it was.
- **Never give an agent's MCP server a write path.** Both servers connect as a
  role `load.py` grants `SELECT` and nothing else: `acme_reader`, or `acme_raw`
  for `sql_raw`. `mcp_sql.py` also sets each transaction read-only, and
  `mcp_metrics.py` only calls `mf query` and `mf list`. Never point either
  server at `acme`; `SECURITY.md` says what a `where` filter can still read.
- **Never run the agents without asking.** Every run spends real API money:
  the 600-run baseline cost $17.71 in agent tokens at list price, plus grading.

## How to work here

- **Compare runs by question, configuration and model**, not by whole answer:
  the answers differ in wording on every run while the numbers do not.
- **Give each run its own MCP server process.** The baseline shared one server
  per configuration, so its wall times include queueing; `ask.py` now starts
  one per run.
- **Read the answers behind a label before reporting it.** The judge is a
  model; the posts cite only labels whose answers were read.
- **Check numbers in a draft against `runs/<stamp>/grades.jsonl` and
  `summary.md`**, not against memory of an earlier run.

## Where things are

| Path | What it holds |
|---|---|
| `load.py`, `data/generate.py` | ACME's fictitious raw data, the `legacy` schema of traps, and the read-only roles the agents' tools connect as |
| `dbt/` | the curated models and the data team's semantic layer |
| `dbt_bi/` | the second semantic layer, standing for a BI tool's, kept by marketing |
| `mcp_sql.py`, `mcp_metrics.py` | the MCP servers the agents use |
| `ask.py` | runs the agents in each configuration |
| `grade.py`, `grade_layers.py` | the judge for part 1 and for the two-layer runs |
| `analyze.py` | summary tables and `cells.csv` for a graded run |
| `reconcile.py`, `reconcile-mapping.json` | compares the metrics both layers define |
| `scripts/` | checks that need a running warehouse and no API call: `verify_reader_role.sh` for what the agents' roles can reach, `check_references.py` for the reference values the posts cite |
| `runs/` | every message, tool call and grade |
| `ossie/` | both semantic layers through the Apache Ossie converters, offline: `setup.sh`, `run.sh` and their outputs |
