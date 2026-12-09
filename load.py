"""Loads ACME Finanz GmbH's raw tables for one day into the warehouse.

The rows come from data/generate.py, copied from qedro-lab, which gives the same
rows for the same day every time. Day 14 is the end of qedro-lab's fourteen-day
scenario. Usage: uv run python load.py [day]
"""

from __future__ import annotations

import sys
from pathlib import Path

import psycopg

sys.path.insert(0, str(Path(__file__).parent / "data"))
import generate

DSN = "postgresql://acme:acme@127.0.0.1:5433/acme"

TABLES = {
    "customers": "customer_id text primary key, name text, email text, postcode text, city text, joined_on date",
    "consent_events": "event_id text primary key, customer_id text, channel text, granted boolean, recorded_on date",
    "orders": "order_id text primary key, customer_id text, amount_eur numeric(10, 2), ordered_on date",
}


def _legacy(conn: psycopg.Connection) -> None:
    """Leftovers a real warehouse accumulates, built from the same raw rows.

    None of them is the right source for any question, and each is a trap an
    agent reading the schema could fall into: a stale copy of the customers,
    an old import that repeats the first 100 orders with amounts in cents, and
    a deprecated view that sums that import per customer.
    """
    conn.execute("drop schema if exists legacy cascade")
    conn.execute("create schema legacy")
    conn.execute(
        "create table legacy.customers_2025 as "
        "select * from raw.customers where joined_on = (select min(joined_on) from raw.customers)"
    )
    conn.execute(
        "create table legacy.orders_import as "
        "select order_id, customer_id, (amount_eur * 100)::integer as amount, "
        "'EUR' as currency, ordered_on as order_date "
        "from raw.orders order by order_id limit 100"
    )
    conn.execute(
        "create view legacy.v_customer_value as "
        "select customer_id, sum(amount) as lifetime_value "
        "from legacy.orders_import group by customer_id"
    )
    conn.execute("comment on view legacy.v_customer_value is 'deprecated 2025-09, do not use'")
    print("legacy: customers_2025, orders_import, v_customer_value")


def main(day: int) -> None:
    rows = generate.rows(day)
    with psycopg.connect(DSN) as conn:
        conn.execute("create schema if not exists raw")
        for name, columns in TABLES.items():
            conn.execute(f"drop table if exists raw.{name} cascade")
            conn.execute(f"create table raw.{name} ({columns})")
            table = rows[name]
            fields = list(table[0])
            with conn.cursor().copy(f"copy raw.{name} ({', '.join(fields)}) from stdin") as copy:
                for row in table:
                    copy.write_row([row[f] for f in fields])
            print(f"raw.{name}: {len(table)} rows")
        _legacy(conn)
        # A role that can read the raw tables and nothing else, for the agent
        # pointed at a warehouse with no curated layer (configuration sql_raw).
        conn.execute(
            "do $$ begin if not exists (select from pg_roles where rolname = 'acme_raw') "
            "then create role acme_raw login password 'acme_raw'; end if; end $$"
        )
        for schema in ("raw", "legacy"):
            conn.execute(f"grant usage on schema {schema} to acme_raw")
            conn.execute(f"grant select on all tables in schema {schema} to acme_raw")
        # No grant on analytics, which dbt creates: a new role has no access
        # to a schema it was not granted, so the curated models stay out of reach.
        print("role acme_raw: select on raw and legacy only")
        _reader(conn)


def _reader(conn: psycopg.Connection) -> None:
    """The role every agent's tools connect as, apart from sql_raw's: it can read and do nothing else.

    Configuration sql and the MetricFlow servers connect as acme_reader, while
    load.py, dbt build and grade.py stay with acme, the user compose.yaml
    creates. dbt drops and recreates the analytics and bi tables on every build,
    so a grant on today's tables would be gone after the next one. Default
    privileges for acme give acme_reader USAGE on every schema and SELECT on
    every table acme creates from now on, whichever dbt project creates it. They
    reach only what is created after this runs, so the schemas and tables that
    already exist are granted explicitly below.
    """
    conn.execute(
        "do $$ begin if not exists (select from pg_roles where rolname = 'acme_reader') "
        "then create role acme_reader login password 'acme_reader'; end if; end $$"
    )
    conn.execute("alter default privileges for role acme grant usage on schemas to acme_reader")
    conn.execute("alter default privileges for role acme grant select on tables to acme_reader")
    existing = conn.execute(
        "select nspname from pg_namespace where nspname in ('raw', 'legacy', 'analytics', 'bi') order by nspname"
    ).fetchall()
    for (schema,) in existing:
        conn.execute(f"grant usage on schema {schema} to acme_reader")
        conn.execute(f"grant select on all tables in schema {schema} to acme_reader")
    # Every role may create temporary tables unless the database says otherwise;
    # without this, acme_reader and acme_raw could still write to a temp table.
    # acme owns the database, so its own privilege is unaffected.
    conn.execute("revoke temporary on database acme from public")
    # Not the boundary, which is the grants above, but a session that forgets
    # to ask for a read-only transaction starts in one anyway.
    conn.execute("alter role acme_reader set default_transaction_read_only = on")
    print(f"role acme_reader: select on {', '.join(s for (s,) in existing)}, and on every table acme creates later")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 14)
