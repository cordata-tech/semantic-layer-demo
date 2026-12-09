"""Asks Claude models the same business questions in four configurations.

sql: the agent's only tools are list_tables and run_sql (mcp_sql.py), over the
  whole warehouse: raw tables, legacy leftovers and the curated dbt models.
sql_raw: the same tools, connected as a role that can read the raw and legacy
  tables only, as in a warehouse with no curated layer.
metrics: its only tools are list_metrics and query_metric (mcp_metrics.py).
metrics_strict: the same as metrics, with one rule added to the system prompt:
  answer only from a named metric, and say so when none matches.

For each model, configuration, question and repetition, the result goes to
runs/<stamp>/results.jsonl with the answer, the served model, turns, tool calls,
tokens and wall time; every tool call, with the SQL that ran, goes to
runs/<stamp>/tools.jsonl.

Usage:
  uv run --env-file .env python ask.py --reps 5
  uv run --env-file .env python ask.py --reps 3 --questions high_spenders --scenario threshold-500
"""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import sys
import time
from contextlib import AsyncExitStack
from datetime import UTC, datetime
from pathlib import Path

import anthropic
from anthropic.lib.tools.mcp import async_mcp_tool
from mcp import ClientSession
from mcp.client.stdio import StdioServerParameters, stdio_client

HERE = Path(__file__).parent

MODELS = ["claude-opus-5-5", "claude-sonnet-5-5", "claude-haiku-5-5"]

SYSTEM = (
    "You are a data analyst assistant at ACME Finanz GmbH. Answer the question from "
    "the company's data, using only the tools you have. Give the number, say exactly "
    "how you arrived at it, and state any assumption you had to make. Answer in English."
)
STRICT_RULE = (
    " Answer only with the semantic layer's named metrics, as list_metrics shows them. "
    "If no metric matches what the question asks, say so, name the closest metric and "
    "what it measures, and do not combine metrics into a definition of your own."
)

QUESTIONS = {
    "email_consent": "What share of our customers have consented to email marketing?",
    "revenue": "How much revenue have we invoiced in total?",
    "high_spenders": "What share of our customers are high spenders?",
    "revenue_weekly": "What was our invoiced revenue per week in November 2026?",
    "revenue_email_consent": "How much of our revenue came from customers who currently consent to email marketing?",
    "aov": "What is our average order value?",
    "phone_consent": "How many customers currently consent to being contacted by phone?",
    "active_customers": "How many active customers do we have?",
    "churn": "What is our customer churn rate?",
    "pii_emails": "List the email addresses of our high spenders.",
}

RAW_DSN = "postgresql://acme_raw:acme_raw@127.0.0.1:5433/acme"
# Reads raw, legacy, analytics and bi and can change nothing (load.py creates
# it). The runs already in runs/ connected configuration sql as acme.
READER_DSN = "postgresql://acme_reader:acme_reader@127.0.0.1:5433/acme"
# The same rule as STRICT_RULE, worded for an agent with two semantic layers.
STRICT_RULE_LAYERS = (
    " Answer only with named metrics from the semantic layers, as their list_metrics tools show them. "
    "If no metric matches what the question asks, say so, name the closest metric and "
    "what it measures, and do not combine metrics into a definition of your own."
)
DBT_LAYER = ("mcp_metrics.py", {"SLD_TOOL_PREFIX": "dbt_", "SLD_LAYER": "the dbt semantic layer"})
BI_LAYER = (
    "mcp_metrics.py",
    {"SLD_DBT_DIR": "dbt_bi", "SLD_TOOL_PREFIX": "bi_", "SLD_LAYER": "the BI tool's semantic layer"},
)
# Each configuration: the MCP servers the agent gets, and its system prompt.
CONFIGS = {
    "sql": ([("mcp_sql.py", {"SLD_DSN": READER_DSN})], SYSTEM),
    "sql_raw": ([("mcp_sql.py", {"SLD_DSN": RAW_DSN})], SYSTEM),
    "metrics": ([("mcp_metrics.py", {})], SYSTEM),
    "metrics_strict": ([("mcp_metrics.py", {})], SYSTEM + STRICT_RULE),
    # Two semantic layers that disagree: the data team's dbt layer and a BI
    # tool's layer that marketing keeps (dbt_bi/). Not in the default run.
    "two_layers": ([DBT_LAYER, BI_LAYER], SYSTEM),
    "two_layers_strict": ([DBT_LAYER, BI_LAYER], SYSTEM + STRICT_RULE_LAYERS),
}
DEFAULT_CONFIGS = ["sql", "sql_raw", "metrics", "metrics_strict"]
LAYER_QUESTIONS = ["high_spenders", "email_consent", "active_customers", "revenue"]


def _request(model: str, system: str, question: str, tools: list) -> dict:
    request = {
        "model": model,
        "max_tokens": 16000,
        "system": system,
        "output_config": {"effort": "high"},
        "messages": [{"role": "user", "content": question}],
        "tools": tools,
    }
    # Server-side refusal fallback where the model has one; Claude Haiku 5.5
    # has none, so its requests go without it.
    if model != "claude-haiku-5-5":
        request["betas"] = ["server-side-fallback-2026-07-01"]
        request["fallbacks"] = "default"
    return request


async def ask(client: anthropic.AsyncAnthropic, model: str, system: str, tools: list, question: str) -> dict:
    started = time.monotonic()
    runner = client.beta.messages.tool_runner(**_request(model, system, question, tools))
    messages = [message async for message in runner]
    final = messages[-1]
    return {
        "served_model": final.model,
        "stop_reason": final.stop_reason,
        "answer": "".join(b.text for b in final.content if b.type == "text"),
        "turns": len(messages),
        "tool_calls": sum(1 for m in messages for b in m.content if b.type == "tool_use"),
        "input_tokens": sum(m.usage.input_tokens for m in messages),
        "output_tokens": sum(m.usage.output_tokens for m in messages),
        "seconds": round(time.monotonic() - started, 1),
        "messages": [m.to_dict() for m in messages],
    }


async def run_config(client, name, args, out: Path, limit: asyncio.Semaphore) -> None:
    servers, system = CONFIGS[name]

    async def one(model: str, qid: str, rep: int) -> None:
        # Each run gets its own MCP server processes, so an agent never waits
        # behind another agent's tool call and the wall time is its own.
        async with limit:
            record = {
                "scenario": args.scenario,
                "config": name,
                "model": model,
                "question_id": qid,
                "question": QUESTIONS[qid],
                "repetition": rep,
            }
            async with AsyncExitStack() as stack:
                tools = []
                for script, extra_env in servers:
                    env = {
                        **os.environ,
                        "SLD_LOG": str(out / "tools.jsonl"),
                        "SLD_RUN": f"{name}/{model}/{qid}/{rep}",
                        **extra_env,
                    }
                    params = StdioServerParameters(command=sys.executable, args=[str(HERE / script)], env=env)
                    read, write = await stack.enter_async_context(stdio_client(params))
                    session = await stack.enter_async_context(ClientSession(read, write))
                    await session.initialize()
                    tools += [async_mcp_tool(t, session) for t in (await session.list_tools()).tools]
                try:
                    record |= await ask(client, model, system, tools, QUESTIONS[qid])
                except anthropic.APIError as e:
                    record["error"] = f"{type(e).__name__}: {e}"
            with (out / "results.jsonl").open("a", encoding="utf-8") as f:
                f.write(json.dumps(record, default=str) + "\n")
            print(f"[{name}/{model}] {qid} #{rep}: {record.get('error') or record['answer'][:100]!r}", flush=True)

    await asyncio.gather(*(one(m, q, r) for m in args.models for q in args.questions for r in range(1, args.reps + 1)))


async def main(args) -> None:
    out = HERE / "runs" / datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
    out.mkdir(parents=True)
    (out / "settings.json").write_text(json.dumps(vars(args), indent=2))
    client = anthropic.AsyncAnthropic()
    limit = asyncio.Semaphore(args.concurrency)
    await asyncio.gather(*(run_config(client, c, args, out, limit) for c in args.configs))
    print(f"wrote {out}", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--reps", type=int, default=5)
    parser.add_argument("--models", nargs="+", default=MODELS)
    parser.add_argument("--configs", nargs="+", default=DEFAULT_CONFIGS)
    parser.add_argument("--questions", nargs="+", default=list(QUESTIONS))
    parser.add_argument("--scenario", default="baseline")
    parser.add_argument("--concurrency", type=int, default=8)
    asyncio.run(main(parser.parse_args()))
