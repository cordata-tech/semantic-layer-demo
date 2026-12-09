#!/usr/bin/env bash
# Checks what SECURITY.md says about acme_reader, the role every agent's tools
# connect as: it can read the four schemas and can change nothing, while a
# MetricFlow `where` filter can still read tables the semantic layer does not
# model. No Anthropic API call, no cost.
#
# Run from the repository root after the setup in README's "Running it":
#   docker compose up -d --wait && uv run python load.py 14
#   (cd dbt && uv run dbt build --profiles-dir .) && (cd dbt_bi && uv run dbt build --profiles-dir .)
#   scripts/verify_reader_role.sh
# Exits 1 if any check fails.

set -uo pipefail

failed=0
pass() { echo "PASS  $1"; }
fail() { echo "FAIL  $1"; failed=$((failed + 1)); }

# psql as a given role over TCP, so the password is checked rather than the socket trusted.
as_role() {
  local role=$1 sql=$2
  docker compose exec -T -e PGPASSWORD="$role" warehouse \
    psql -h 127.0.0.1 -U "$role" -d acme -v ON_ERROR_STOP=1 -tAc "$sql" 2>&1
}

# expect_ok NAME ROLE SQL: the statement must succeed.
expect_ok() {
  local out
  if out=$(as_role "$2" "$3"); then pass "$1 ($out)"; else fail "$1: $out"; fi
}

# expect_refused NAME ROLE SQL PATTERN: the statement must fail with an error matching PATTERN.
expect_refused() {
  local out
  if out=$(as_role "$2" "$3"); then
    fail "$1: succeeded, expected an error"
  elif grep -qiE "$4" <<<"$out"; then
    pass "$1 ($(grep -iE 'ERROR' <<<"$out" | head -1))"
  else
    fail "$1: failed with an unexpected error: $out"
  fi
}

echo "acme_reader can read all four schemas"
expect_ok "select from raw, legacy, analytics and bi" acme_reader \
  "select (select count(*) from raw.customers), (select count(*) from legacy.v_customer_value), (select count(*) from analytics.crm_customers), (select count(*) from bi.bi_invoices)"

echo "acme_reader cannot change anything, even after leaving read-only mode"
expect_refused "insert in its default read-only session" acme_reader \
  "insert into raw.customers (customer_id) values ('x')" "read-only transaction"
expect_refused "insert in a read-write transaction" acme_reader \
  "set default_transaction_read_only = off; begin read write; insert into raw.customers (customer_id) values ('x'); commit" \
  "permission denied"
expect_refused "create a table in analytics" acme_reader \
  "set default_transaction_read_only = off; begin read write; create table analytics.x (i int); commit" \
  "permission denied"
expect_refused "create a temporary table" acme_reader \
  "set default_transaction_read_only = off; begin read write; create temp table t (i int); commit" \
  "permission denied"
expect_refused "delete from analytics" acme_reader \
  "set default_transaction_read_only = off; begin read write; delete from analytics.billing_invoices; commit" \
  "permission denied"
expect_refused "end a read-only transaction, then insert" acme_reader \
  "begin read only; select 1; commit; insert into raw.customers (customer_id) values ('x')" \
  "read-only transaction|permission denied"

echo "acme_raw, the sql_raw configuration's role, cannot see the curated models"
expect_refused "select from analytics" acme_raw \
  "select count(*) from analytics.crm_customers" "permission denied"

echo "MetricFlow runs as acme_reader, as mcp_metrics.py runs it"
for project in dbt dbt_bi; do
  if out=$(cd "$project" && SLD_DB_USER=acme_reader SLD_DB_PASSWORD=acme_reader uv run mf query --metrics revenue_eur --quiet 2>&1) \
    && grep -qE '[0-9]' <<<"$out"; then
    pass "mf query in $project"
  else
    fail "mf query in $project: $out"
  fi
done

# The known limit SECURITY.md names: a where filter is raw SQL, so it can read a
# table the semantic layer does not model. This filter reaches raw.customers'
# email column and succeeds; the grants still stop it from writing.
echo "Known limit: a where filter can read a table the semantic layer does not model"
filter="{{ Dimension('customer__city') }} is not null and exists (select 1 from raw.customers where email is not null)"
if out=$(cd dbt && SLD_DB_USER=acme_reader SLD_DB_PASSWORD=acme_reader uv run mf query --metrics customers --where "$filter" --quiet 2>&1) \
  && grep -qE '[0-9]' <<<"$out"; then
  pass "a filter reading raw.customers.email runs (the documented limit holds as described)"
else
  fail "the documented read limit did not behave as SECURITY.md describes: $out"
fi

echo "acme is a superuser and reserved for load.py, dbt build and grade.py"
expect_ok "role attributes" acme "select string_agg(rolname || '=' || rolsuper, ', ' order by rolname) from pg_roles where rolname in ('acme', 'acme_raw', 'acme_reader')"

echo
if [ "$failed" -eq 0 ]; then echo "all checks passed"; else echo "$failed check(s) failed"; fi
exit $((failed > 0))
