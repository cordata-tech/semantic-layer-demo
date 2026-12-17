"""Definition diff between Ossie documents.

  defdiff.py layers   compare the dbt/ and dbt_bi/ documents, as reconcile.py compares values
  defdiff.py trips    compare each project's document with what each round trip returned

Compares metrics by name (and through reconcile-mapping.json's pairs): the SQL
expression with whitespace collapsed, the owner in the DBT extension, and the
description. Datasets are compared by name and source. Prints one line per difference.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).parent
OUT = HERE / "out"
MAPPING = HERE.parent / "reconcile-mapping.json"


def load(path: Path) -> dict:
    doc = yaml.safe_load(path.read_text())
    # Ossie 0.1.1 (dbt-core's osi_document.json) nests the model in a list.
    return doc["semantic_model"][0] if "semantic_model" in doc else doc


def sql(expr: dict | None) -> str | None:
    if not expr:
        return None
    if expr.get("sql"):
        text = expr["sql"]
    else:
        alts = expr.get("nonportable_dialects") or expr.get("dialects") or []
        text = alts[0]["expression"] if alts else None
    return re.sub(r"\s+", " ", text).strip() if text else None


def owner(obj: dict) -> str | None:
    for ext in obj.get("nonportable_extensions") or []:
        if ext.get("vendor_name") == "DBT":
            return ((ext.get("data") or {}).get("meta") or {}).get("owner")
    return None


def metrics(doc: dict) -> dict[str, dict]:
    found = {m["name"]: m for m in doc.get("metrics") or []}
    for ds in doc.get("datasets") or []:
        for m in ds.get("metrics") or []:
            found.setdefault(m["name"], m)
    return found


def compare_metric(a: dict, b: dict) -> list[str]:
    out = []
    if sql(a.get("expression")) != sql(b.get("expression")):
        out.append(f"expression: {sql(a.get('expression'))!r} vs {sql(b.get('expression'))!r}")
    if owner(a) != owner(b):
        out.append(f"owner: {owner(a)} vs {owner(b)}")
    da, db = (a.get("description") or "").strip(), (b.get("description") or "").strip()
    if da != db:
        out.append(f"description: {da!r} vs {db!r}")
    return out


def diff(a: dict, b: dict, pairs: list[tuple[str, str]] | None = None) -> list[str]:
    pairs = pairs or []
    ma, mb = metrics(a), metrics(b)
    lines = []
    for name in sorted(ma.keys() & mb.keys()):
        lines += [f"metric {name}: {d}" for d in compare_metric(ma[name], mb[name])]
    for x, y in pairs:
        if x in ma and y in mb:
            lines += [f"metric {x} ~ {y} (mapped): {d}" for d in compare_metric(ma[x], mb[y])]
    mapped_a, mapped_b = {x for x, _ in pairs}, {y for _, y in pairs}
    for name in sorted(ma.keys() - mb.keys() - mapped_a):
        lines.append(f"metric {name}: only in the first")
    for name in sorted(mb.keys() - ma.keys() - mapped_b):
        lines.append(f"metric {name}: only in the second")
    da = {d["name"]: d for d in a.get("datasets") or []}
    db = {d["name"]: d for d in b.get("datasets") or []}
    for name in sorted(da.keys() & db.keys()):
        if da[name].get("source") != db[name].get("source"):
            lines.append(f"dataset {name}: source {da[name].get('source')!r} vs {db[name].get('source')!r}")
        fa = {f["name"]: f for f in da[name].get("fields") or []}
        fb = {f["name"]: f for f in db[name].get("fields") or []}
        for f in sorted(fa.keys() & fb.keys()):
            if sql(fa[f].get("expression")) != sql(fb[f].get("expression")):
                lines.append(f"field {name}.{f}: {sql(fa[f].get('expression'))!r} vs {sql(fb[f].get('expression'))!r}")
        for f in sorted(fa.keys() ^ fb.keys()):
            lines.append(f"field {name}.{f}: only in the {'first' if f in fa else 'second'}")
    for name in sorted(da.keys() ^ db.keys()):
        lines.append(f"dataset {name}: only in the {'first' if name in da else 'second'}")
    return lines


def main() -> None:
    mode = sys.argv[1]
    if mode == "layers":
        pairs = [(p["dbt"], p["bi"]) for p in json.loads(MAPPING.read_text())]
        for label, a, b in [
            ("apache converter", OUT / "dbt/ossie.yaml", OUT / "dbt_bi/ossie.yaml"),
            ("dbt-core osi_document.json", HERE / "in/dbt.osi_document.json", HERE / "in/dbt_bi.osi_document.json"),
        ]:
            print(f"===== dbt/ vs dbt_bi/, {label}")
            for line in diff(load(a), load(b), pairs):
                print("  " + line)
    else:
        for p in ["dbt", "dbt_bi"]:
            src = load(OUT / p / "ossie.yaml")
            for label, back in [
                ("dbt round trip", OUT / p / "back.ossie.yaml"),
                ("Power BI round trip", OUT / p / "powerbi/back.ossie.yaml"),
            ]:
                lines = diff(src, load(back))
                print(f"===== {p}: {label}, {len(lines)} differences")
                for line in lines:
                    print("  " + line)


if __name__ == "__main__":
    main()
