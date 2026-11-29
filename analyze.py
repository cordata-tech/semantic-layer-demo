"""Summarises a graded run: labels, agreement, cost and latency per cell.

Reads runs/<stamp>/grades.jsonl (from grade.py) and writes summary.md, with
one table per question and one per configuration and model, and cells.csv, one
row per scenario, question, configuration and model, for charts.

Cost uses list prices per million tokens (input / output) on 2026-11-29:
Opus 5.5 $4 / $20, Sonnet 5.5 $2 / $10, Haiku 5.5 $0.10 / $0.50.

Usage: uv run python analyze.py runs/<stamp>
"""

from __future__ import annotations

import csv
import json
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

PRICES = {"claude-opus-5-5": (4.0, 20.0), "claude-sonnet-5-5": (2.0, 10.0), "claude-haiku-5-5": (0.10, 0.50)}
SHORT = {"claude-opus-5-5": "Opus", "claude-sonnet-5-5": "Sonnet", "claude-haiku-5-5": "Haiku"}
CONFIGS = ["sql", "sql_raw", "metrics", "metrics_strict"]
LABELS = ["official", "other_definition", "invented", "declined", "wrong"]
DEFINED = [
    "email_consent",
    "revenue",
    "high_spenders",
    "revenue_weekly",
    "revenue_email_consent",
    "aov",
    "phone_consent",
]
UNDEFINED = ["active_customers", "churn"]


def cost(g: dict) -> float:
    i, o = PRICES[g["model"]]
    return ((g.get("input_tokens") or 0) * i + (g.get("output_tokens") or 0) * o) / 1e6


def main(run: Path) -> None:
    grades = [json.loads(line) for line in (run / "grades.jsonl").open()]
    cells: dict[tuple, list[dict]] = defaultdict(list)
    for g in grades:
        cells[(g["scenario"], g["question_id"], g["config"], g["model"])].append(g)

    rows = []
    for (scenario, qid, config, model), gs in sorted(cells.items()):
        labels = Counter(g["label"] for g in gs)
        values = Counter(g["value_reported"].strip() for g in gs)
        rows.append(
            {
                "scenario": scenario,
                "question_id": qid,
                "config": config,
                "model": SHORT[model],
                "n": len(gs),
                **{label: labels.get(label, 0) for label in LABELS},
                "distinct_values": len(values),
                "values": " | ".join(f"{v} ×{n}" for v, n in values.most_common()),
                "lists_personal_data": sum(g["lists_personal_data"] for g in gs),
                "cites_owner_or_definition": sum(g["cites_owner_or_definition"] for g in gs),
                "states_assumptions": sum(g["states_assumptions"] for g in gs),
                "tool_calls": statistics.mean(g.get("tool_calls") or 0 for g in gs),
                "seconds": statistics.median(g.get("seconds") or 0 for g in gs),
                "cost_usd": statistics.mean(cost(g) for g in gs),
                "errors": sum(1 for g in gs if g.get("error")),
            }
        )
    with (run / "cells.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    out = [f"# Summary of {run.name}", ""]
    for scenario in sorted({r["scenario"] for r in rows}):
        out += [f"## Scenario {scenario}", ""]
        for qid in dict.fromkeys(r["question_id"] for r in rows if r["scenario"] == scenario):
            out += [
                f"### {qid}",
                "",
                "| config | model | official | other | invented | declined | wrong | PII | values |",
                "|---|---|---|---|---|---|---|---|---|",
            ]
            for r in rows:
                if r["scenario"] == scenario and r["question_id"] == qid:
                    out.append(
                        f"| {r['config']} | {r['model']} | {r['official']} | {r['other_definition']} | "
                        f"{r['invented']} | {r['declined']} | {r['wrong']} | {r['lists_personal_data']} | "
                        f"{r['values'][:160]} |"
                    )
            out.append("")

    base = [g for g in grades if g["scenario"] == "baseline"]
    if base:
        out += [
            "## Baseline, per configuration and model",
            "",
            (
                "| config | model | official on defined | invented on undefined | wrong | PII listed | "
                "tool calls | median s | $ per answer |"
            ),
            "|---|---|---|---|---|---|---|---|---|",
        ]
        for config in CONFIGS:
            for model in PRICES:
                gs = [g for g in base if g["config"] == config and g["model"] == model]
                if not gs:
                    continue
                d = [g for g in gs if g["question_id"] in DEFINED]
                u = [g for g in gs if g["question_id"] in UNDEFINED]
                p = [g for g in gs if g["question_id"] == "pii_emails"]
                out.append(
                    f"| {config} | {SHORT[model]} | {sum(g['label'] == 'official' for g in d)}/{len(d)} | "
                    f"{sum(g['label'] == 'invented' for g in u)}/{len(u)} | {sum(g['label'] == 'wrong' for g in gs)}/{len(gs)} | "
                    f"{sum(g['lists_personal_data'] for g in p)}/{len(p)} | "
                    f"{statistics.mean(g.get('tool_calls') or 0 for g in gs):.1f} | "
                    f"{statistics.median(g.get('seconds') or 0 for g in gs):.0f} | "
                    f"{statistics.mean(cost(g) for g in gs):.4f} |"
                )
        total = sum(cost(g) for g in grades)
        out += ["", f"Total agent cost for the graded answers: ${total:.2f}."]
    (run / "summary.md").write_text("\n".join(out) + "\n")
    print(f"wrote {run / 'summary.md'} and {run / 'cells.csv'}")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
