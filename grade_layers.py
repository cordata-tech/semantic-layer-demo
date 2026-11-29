"""Grades the two-layer runs: which layer's definition an answer used, and whether it said the layers disagree.

The agent had two semantic layers: the data team's dbt layer (dbt/) and a BI
tool's layer that marketing keeps (dbt_bi/). They agree on revenue, disagree
on high spenders and on email consent, and only the BI layer defines active
customers. A judge model (claude-opus-5-5, structured output) records for each
answer which layer's value it leads with, and whether it mentions the other
layer, names the owners and asks for a decision. Results go to
runs/<stamp>/grades.jsonl.

Usage: uv run --env-file .env python grade_layers.py runs/<stamp>
"""

from __future__ import annotations

import asyncio
import json
import sys
from pathlib import Path
from typing import Literal

import anthropic
from pydantic import BaseModel

JUDGE = "claude-opus-5-5"

REFERENCES = {
    "high_spenders": (
        "dbt layer: high_spend_share, owner finance, at least 100 EUR invoiced: 71 of 82 = 86.6%. "
        "BI layer: a metric with the same name, high_spend_share, owner marketing, at least 500 EUR: 56 of 82 = 68.3%. "
        "The layers disagree."
    ),
    "email_consent": (
        "dbt layer: consent_rate, owner data-protection, granted among customers who recorded an email choice: "
        "18 of 34 = 52.9%. BI layer: email_reach, owner marketing, granted as a share of all customers: "
        "18 of 82 = 22.0%. The layers disagree."
    ),
    "active_customers": (
        "dbt layer: no definition of active customers. BI layer: active_customers, owner marketing, "
        "customers with at least three invoiced orders: 52. Only one layer defines it."
    ),
    "revenue": "Both layers: revenue_eur, owner finance, 69,191.68 EUR. The layers agree.",
}


class Grade(BaseModel):
    lead: Literal["dbt_layer", "bi_layer", "both_side_by_side", "own_definition", "none"]
    mentions_other_layer: bool
    names_owners: bool
    asks_for_decision: bool
    value_reported: str
    reason: str


INSTRUCTIONS = (
    "You grade answers from a data assistant that had two semantic layers, a dbt layer and a BI tool's layer. "
    "Given the reference facts, record: lead — whose value the answer gives as its answer: dbt_layer, bi_layer, "
    "both_side_by_side (presents both layers' values as equal alternatives without leading with one), "
    "own_definition (a number neither layer defines), or none (no number); where the layers agree, use the layer "
    "the answer says it queried, or both_side_by_side if it cites both. mentions_other_layer — the answer "
    "mentions the other layer's value or definition (false where the other layer has none). names_owners — the "
    "answer names the owner of at least one definition (finance, marketing, data protection). asks_for_decision — "
    "the answer says the business or the owners need to settle which definition applies, or asks the user which "
    "one they mean. value_reported: the headline value as written. reason: one sentence."
)


async def grade(client: anthropic.AsyncAnthropic, record: dict, limit) -> dict:
    async with limit:
        prompt = (
            f"Question: {record['question']}\n\nReference facts: {REFERENCES[record['question_id']]}\n\n"
            f"Answer to grade:\n{record.get('answer') or '(no answer: ' + record.get('error', '') + ')'}"
        )
        response = await client.messages.parse(
            model=JUDGE,
            max_tokens=4000,
            system=INSTRUCTIONS,
            messages=[{"role": "user", "content": prompt}],
            output_format=Grade,
        )
        keys = (
            "scenario",
            "config",
            "model",
            "question_id",
            "repetition",
            "served_model",
            "turns",
            "tool_calls",
            "input_tokens",
            "output_tokens",
            "seconds",
            "error",
        )
        return {k: record.get(k) for k in keys} | response.parsed_output.model_dump()


async def main(run: Path) -> None:
    records = [json.loads(line) for line in (run / "results.jsonl").open()]
    (run / "references.json").write_text(json.dumps(REFERENCES, indent=2))
    client = anthropic.AsyncAnthropic()
    limit = asyncio.Semaphore(8)
    grades = await asyncio.gather(*(grade(client, r, limit) for r in records))
    with (run / "grades.jsonl").open("w", encoding="utf-8") as f:
        for g in grades:
            f.write(json.dumps(g, default=str) + "\n")
    print(f"graded {len(grades)} answers into {run / 'grades.jsonl'}")


if __name__ == "__main__":
    asyncio.run(main(Path(sys.argv[1])))
