# agentsnap-py Integration Guide

## What It Is

`agentsnap-py` is a Python library (PyPI: `agentsnap-py`) for tracking LLM call costs. It writes one JSONL entry per call and provides query functions for aggregated costs. Created by Mukunda Katta as part of the Hermes Agent Challenge.

## Install

```bash
pip install agentsnap-py
```

## Basic Usage

```python
from agentsnap import AgentSnap

# Initialize (path to JSONL file, defaults to ./usage.jsonl)
snap = AgentSnap(path="~/.hermes/logs/costs.jsonl")

# Record an LLM call
snap.record(
    run_id="session-20260601",
    model="deepseek-v4-flash",
    input_tokens=1240,
    output_tokens=380,
)

# Query functions
snap.total_cost()              # All-time total
snap.cost_for_run("session-20260601")  # Specific session
snap.since(hours=24)           # Last 24 hours
```

Each `UsageSummary` has: `.usd`, `.tokens`, `.calls`.

## Custom Pricing

```python
rates = {
    "deepseek-v4-flash": {"input": 0.10 / 1_000_000, "output": 0.20 / 1_000_000},
    "deepseek-v4-pro":   {"input": 1.74 / 1_000_000, "output": 4.00 / 1_000_000},
    "claude-sonnet-4-6": {"input": 3.00 / 1_000_000, "output": 15.00 / 1_000_000},
}
snap = AgentSnap(path="./costs.jsonl", rates=rates)
```

## Output Format (JSONL)

Each line is a JSON object:
```json
{"run_id": "session-abc", "model": "deepseek-v4-flash", "input_tokens": 1240, "output_tokens": 380, "cost_usd": 0.0002, "ts": 1748107200.5}
```

## Pitfalls

- **Doesn't fetch provider billing data** — computes from token counts × configured rates
- **Doesn't provide real-time alerts** — it's query-based; pair with a cron job for daily reports
- **Update rates when pricing changes** — stale rates produce wrong cost numbers
