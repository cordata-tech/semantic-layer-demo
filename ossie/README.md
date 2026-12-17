# Both semantic layers through Apache Ossie

[Apache Ossie](https://github.com/apache/ossie), formerly the Open Semantic
Interchange (OSI), is an open specification for semantic models: datasets,
fields, metrics and the relationships between them, written once and converted
to each tool's own format. This folder takes the demo's two MetricFlow layers,
[dbt/](../dbt/) and [dbt_bi/](../dbt_bi/), through the
[reference converters](https://github.com/apache/ossie-converters) for dbt,
Databricks and Power BI and back again, and records what each round trip
returned. It then compares the two layers' definitions through their Ossie
documents, the comparison [reconcile.py](../reconcile.py) makes by value.

Everything here ran offline on 2026-12-16, with the converters at commit
`5443d97` and their `ossie` submodule at `0d83b6d` (spec 0.3.0.dev0). No
converter connected to a warehouse, Databricks or Power BI, so a "deploy" below
means the files a converter wrote, not objects created anywhere. The inputs are
the `target/` files `dbt parse` wrote at this repository's commit `fff4348`:
MetricFlow's `semantic_manifest.json`, and the `osi_document.json` that
dbt-core writes itself, in Ossie 0.1.1.

## What each round trip returned

The grader in the converters' repository
(`ossie/compliance/portability/grader/grade.py`) compared each document with
what came back, metric by metric.

For `dbt/`, with 9 metrics:

- **dbt to Ossie and back: 5 of 9 return.** `revenue_eur` comes back
  unchanged, and four come back in an equivalent form, with
  `x IS NOT NULL` written as `NOT x IS NULL`, for instance. `high_spend_customers`
  and `high_spend_share` are dropped because the converter leaves their filter
  unresolved (`apache/ossie-converters#444`). `consent_rate` and
  `consents_granted_metric` are dropped on the way back to dbt, which refuses
  the expressions the same converter wrote on the way in: "MetricFlow SIMPLE
  metrics require one supported aggregation over a safe scalar expression owned
  by exactly one semantic model".
- **Ossie to Power BI and back: 2 of 9 become DAX measures** (`revenue_eur`,
  `customers`); the other seven are `BLANK()` placeholders. The owner is lost
  on every metric, and every field's dialect comes back relabelled from
  `OSSIE_SQL_2026` to `ANSI_SQL`.
- **Ossie to Databricks: the converter refuses the whole model** because of
  one field. The dbt converter writes `consent_choice`
  (`customer_id || '-' || channel`) as `ANSI_SQL` only, and the Databricks
  converter does not read `ANSI_SQL` as Databricks SQL. Every compiled query is
  refused with `E_AMBIGUOUS_PATH: 5 paths lead from invoices to customers`.

For `dbt_bi/`, with 7 metrics:

- **dbt round trip: 7 of 7 return,** one unchanged and six in an equivalent
  `CASE WHEN` form.
- **Power BI: 2 of 7 become DAX measures.**
- **Databricks: the converter writes two metric views with dimensions and no
  measures,** because every metric sits at the model's root rather than on a
  dataset. Their `source` is written in double quotes,
  `'"acme"."bi"."bi_invoices"'`, where Databricks SQL quotes names with
  backticks; whether a warehouse accepts that has not been tested. The compiled
  queries are refused because `customer_value` is built on a query rather than
  a table.

dbt-core's `osi_document.json` is refused by the dbt and Databricks converters,
which read spec 0.3.0.dev0, and accepted by the Power BI export. The dbt
converter at `main` (`d8d703a`, 2026-12-15) writes byte-identical output to the
pinned commit for these inputs.

## Comparing the two layers' definitions

[defdiff.py](defdiff.py) compares two Ossie documents metric by metric
(expression, owner, description, datasets), with
[reconcile-mapping.json](../reconcile-mapping.json)'s pair, and compares each
document with what each round trip returned.

- **`high_spend_*` is reported as different, for an incidental reason.** The
  values differ because `dbt_bi/` draws the high-spend line at 500 EUR and
  `dbt/` at 100 EUR. That threshold lives in the SQL of the dbt model under
  each dataset, which Ossie records only as a table name, so both metric
  expressions read `spend_band = 'high'`. The script reports them as different
  only because the layers name their datasets differently (`customers`,
  `customer_value`) and `dbt/`'s filter stays unresolved. The threshold appears
  in the documents only in the description text. The owners differ as well,
  finance in `dbt/` and marketing in `dbt_bi/`, and the script reports that.
- **`customers` has two owners, crm and marketing.** The script finds that
  through the apache converter, which keeps `meta.owner`; dbt-core's
  `osi_document.json` drops the owner, so the script cannot find it there.
- **The metrics only one layer defines are found:** `active_customers` and
  `email_reachable_customers` in `dbt_bi/`, four others in `dbt/`. The consent
  pair, `consent_rate` and `email_reach`, is compared only through the mapping,
  as in `reconcile.py`.
- **`revenue_eur` reads a different table in each layer**, `bi_invoices` in
  `dbt_bi/` and `billing_invoices` in `dbt/`, which a comparison of values
  cannot see because both give the same number.
- **The round trips add differences of their own:** the dbt round trip 8 for
  `dbt/` and 6 for `dbt_bi/`, the Power BI round trip 25 and 14 (owners lost,
  expressions turned into `NULL`, the catalog dropped from every source).

With the converters at these commits, a definition diff through Ossie cannot
yet run as a check in CI. It would need the filter resolution of
`apache/ossie-converters#444`, the dbt converter accepting its own output, the
Power BI converter keeping owners, expressions and the catalog, dbt-core's
document keeping owners, and a mapping of dataset names between the layers.
The last of these is a decision for the layers' owners rather than a converter
change.

## Running it

Needs git and [uv](https://docs.astral.sh/uv/); no API key, Docker or account.

```bash
bash ossie/setup.sh   # converters at both commits, into ossie/.converters/ (git-ignored)
bash ossie/run.sh     # rewrites ossie/out/ and prints every step's exit code
```

A converter that refuses its input is a result rather than an error, so
`run.sh` does not stop at a non-zero exit code and records each one in
`out/exit-codes.txt`. It also rewrites absolute paths in tracebacks to paths
relative to this folder, so the outputs do not depend on where the repository
was cloned.

| Path | What it holds |
|---|---|
| `in/` | the four input files from `dbt/target/` and `dbt_bi/target/` |
| `queries/` | one Databricks query per metric, grouped by a dimension |
| `out/<layer>/ossie.yaml` | the layer as an Ossie document, with `validate.txt` |
| `out/<layer>/grade.dbt.txt`, `grade.microsoft.txt` | the grader's verdict per metric for the dbt and Power BI round trips |
| `out/<layer>/databricks/`, `powerbi/` | the metric views, compiled queries and `model.bim` the converters wrote, with their logs and reports |
| `out/<layer>/dbtcore/` | the converters' handling of dbt-core's `osi_document.json` |
| `out/main/` | the dbt round trip at converters `main` |
| `out/defdiff-layers.txt`, `defdiff-trips.txt` | the definition diff described above |
