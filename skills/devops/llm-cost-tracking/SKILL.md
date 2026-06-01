---
name: llm-cost-tracking
description: "Track and report AI model API costs across Hermes, Claude Code, and cc-switch — token usage from built-in insights, dollar-cost computation from model pricing, automated cron-based $1 threshold alerts, monthly billing rollover, and integration with agentsnap-py for per-call logging."
version: 2.0.0
author: Hermes Agent
platforms: [linux, macos, wsl]
metadata:
  hermes:
    tags: [cost, monitoring, billing, tokens, deepseek, hermes]
    related_skills: [hermes-agent, cc-switch, cost-aware-llm-pipeline]
---

# LLM Cost Tracking

Monitor how much your AI agent sessions cost across Hermes, Claude Code, and other tools. Covers ad-hoc queries, automated cron-based $1 threshold alerts with monthly rollover, and per-call logging via agentsnap-py.

## Quick Start

### One-shot cost check

```bash
python3 ~/.hermes/skills/devops/llm-cost-tracking/scripts/track-cost.py
```

### Built-in Hermes insights (tokens only, no dollars)

```bash
hermes insights --days 7
hermes insights --days 30 --source feishu
```

---

## Automated Cost Tracking (Preferred)

Queries `~/.hermes/state.db` (the `sessions` table) directly — each session record has `input_tokens`, `output_tokens`, and `model` columns. Computes cost locally using configurable per-model pricing. No proxy needed, works with any provider.

### State file

Persistent state at `~/.hermes/cost-tracker/state.json` tracks cumulative cost, last alert threshold, and current-month budget. Initialize from existing history:

```bash
python3 ~/.hermes/skills/devops/llm-cost-tracking/scripts/track-cost.py --init
```

### Setup: $1 Threshold Alerts + Monthly Report

Create a no-agent cron job that runs the watchdog script every 6 hours:

```bash
# 1. Copy the watchdog template to ~/.hermes/scripts/
cp ~/.hermes/skills/devops/llm-cost-tracking/templates/hermes-cost-watchdog.sh \
   ~/.hermes/scripts/hermes-cost-watchdog.sh
chmod +x ~/.hermes/scripts/hermes-cost-watchdog.sh

# 2. Initialize tracking state from existing session history
python3 ~/.hermes/skills/devops/llm-cost-tracking/scripts/track-cost.py --init

# 3. Create the cron job (runs every 6h, silent when nothing to report)
hermes cron create \
  --schedule "every 6 hours" \
  --name "cost-alert" \
  --no-agent \
  --script hermes-cost-watchdog.sh
```

The watchdog:
- Runs `track-cost.py --alert` which queries all sessions, computes cost, compares against state
- When cumulative cost crosses a new $1 threshold → prints alert → delivered to your home channel
- When the month rolls over → prints monthly bill → delivered to your home channel
- No threshold crossed → empty output → nothing delivered (watchdog stays silent)

### Known costs (DeepSeek V4 Flash)

```
Current: ~$0.12 after 10 sessions over 2 days
At this rate: ~$1/month, next $1 alert in ~8-10 days
```

---

## Model Pricing Reference

### DeepSeek

| Model | Input ($/1M tokens) | Output ($/1M tokens) |
|-------|:-------------------:|:--------------------:|
| deepseek-v4-pro | $1.74 | — |
| deepseek-v4-flash | $0.10 | $0.20 |
| deepseek-chat (V3) | $0.27 | $1.10 |
| deepseek-reasoner (R1) | $0.55 | $2.19 |

### Anthropic

| Model | Input ($/1M) | Output ($/1M) |
|-------|:-----------:|:------------:|
| claude-opus-4 | $15.00 | $75.00 |
| claude-opus-4-6 | $5.00 | $25.00 |
| claude-sonnet-4-6 | $3.00 | $15.00 |
| claude-haiku-4-5 | $0.25 | $1.25 |

### OpenAI

| Model | Input ($/1M) | Output ($/1M) |
|-------|:-----------:|:------------:|
| gpt-4o | $2.50 | $10.00 |
| gpt-4o-mini | $0.15 | $0.60 |

Customize pricing at `~/.hermes/cost-tracker/pricing.json` (auto-created from `references/pricing.json` on first `--init`).

---

## Skill Files

| File | Purpose |
|------|---------|
| `scripts/track-cost.py` | Core script — query, init, alert, report |
| `references/pricing.json` | Machine-readable model pricing table |
| `templates/hermes-cost-watchdog.sh` | Cron watchdog — silent when no alert, loud on $1 hit |
| `references/deepseek-pricing.md` | DeepSeek pricing notes |
| `references/agentsnap-integration.md` | Per-call logging with agentsnap-py |

## CC-Switch Cost Check

If Claude Code runs through the cc-switch proxy:

```bash
cd ~/.cc-switch && python3 -c "
import sqlite3
conn = sqlite3.connect('cc-switch.db')
cur = conn.cursor()
cur.execute('SELECT app_type, model, SUM(CAST(total_cost_usd AS REAL)) FROM proxy_request_logs GROUP BY app_type')
for r in cur.fetchall():
    print(f'{r[0]}: \${r[2]:.4f}')
"
```

If `proxy_request_logs` is empty, requests bypass the proxy — use the Hermes state.db approach instead.

## agentsnap-py (Per-Call Granularity)

For per-call detail beyond session-level aggregates:

```bash
pip install agentsnap-py
```

```python
from agentsnap import AgentSnap
snap = AgentSnap(path="./logs/usage.jsonl")
snap.record(run_id="sess-abc", model="deepseek-v4-flash",
            input_tokens=1240, output_tokens=380)
totals = snap.total_cost()
print(f"Total: ${totals.usd:.4f}")
```

## Why Hermes Insights Total Tokens ≠ Input + Output

The "Total tokens" line may include cached tokens (`cache_read_tokens`, `cache_creation_tokens`, `reasoning_tokens`). For cost purposes, use fresh input + output only (cached tokens are typically billed at a discount or not at all). The `track-cost.py` script only counts input and output tokens to avoid over-estimating.

## Pitfalls

1. **Pricing changes** — model prices change over time. Update `~/.hermes/cost-tracker/pricing.json` when pricing announcements happen
2. **state.db query only** — `track-cost.py` reads Hermes' session store. If sessions are pruned (`hermes sessions prune`), old cost data is lost
3. **CC-switch proxy logs may be empty** — only populated when LLM calls route through the cc-switch proxy. For Hermes-native calls, use the state.db approach
4. **Cached tokens** — `hermes insights` total may include cache tokens. Always use input + output for cost estimation
