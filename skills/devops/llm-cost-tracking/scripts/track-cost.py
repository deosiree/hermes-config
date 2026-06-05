#!/usr/bin/env python3
"""
Hermes Cost Tracker - Token usage and cost tracking from Hermes state.db

Usage:
  python3 track-cost.py                   # Print summary report
  python3 track-cost.py --json            # JSON output (for cron)
  python3 track-cost.py --init            # Initialize state file from DB
  python3 track-cost.py --alert           # Check thresholds, return alert text if crossed
  python3 track-cost.py --monthly-report  # Generate monthly cost report

Files:
  ~/.hermes/cost-tracker/state.json       # Persistent tracking state
  ~/.hermes/cost-tracker/pricing.json     # Model pricing config
"""

import json, os, sqlite3, sys, time
from datetime import datetime, timezone
from pathlib import Path

HERMES_HOME = Path.home() / ".hermes"
STATE_DB = HERMES_HOME / "state.db"
TRACKER_DIR = HERMES_HOME / "cost-tracker"
STATE_FILE = TRACKER_DIR / "state.json"

# DeepSeek V4 Flash pricing (default fallback)
DEFAULT_PRICING = {
    "deepseek-v4-flash": {"input_per_m": 0.10, "output_per_m": 0.20},
    "deepseek-v4-pro": {"input_per_m": 0.40, "output_per_m": 1.20},
    "default": {"input_per_m": 0.50, "output_per_m": 1.50},
}

ALERT_INTERVAL = 1.0  # Alert every $1


def load_pricing():
    """Load pricing config from ~/.hermes/cost-tracker/pricing.json."""
    pricing_file = TRACKER_DIR / "pricing.json"
    if pricing_file.exists():
        try:
            return json.loads(pricing_file.read_text())
        except (json.JSONDecodeError, OSError):
            pass
    return DEFAULT_PRICING


def get_cost(model: str, input_tokens: int, output_tokens: int, pricing: dict) -> float:
    """Compute cost in USD for a given model and token counts."""
    rates = pricing.get(model) or pricing.get("default", {"input_per_m": 0.50, "output_per_m": 1.50})
    input_cost = (input_tokens / 1_000_000) * rates["input_per_m"]
    output_cost = (output_tokens / 1_000_000) * rates["output_per_m"]
    return round(input_cost + output_cost, 6)


def query_all_sessions():
    """Query all sessions from state.db with token counts."""
    conn = sqlite3.connect(str(STATE_DB))
    cur = conn.cursor()
    cur.execute("""
        SELECT id, title, model, input_tokens, output_tokens,
               estimated_cost_usd, started_at, ended_at
        FROM sessions
        ORDER BY started_at ASC
    """)
    rows = cur.fetchall()
    conn.close()
    return rows


def load_state():
    """Load tracking state from file."""
    if STATE_FILE.exists():
        try:
            return json.loads(STATE_FILE.read_text())
        except (json.JSONDecodeError, OSError):
            pass
    return {
        "total_input_tokens": 0,
        "total_output_tokens": 0,
        "total_cost_usd": 0.0,
        "last_alert_threshold": 0,
        "month": datetime.now().strftime("%Y-%m"),
        "month_input_tokens": 0,
        "month_output_tokens": 0,
        "month_cost_usd": 0.0,
        "month_alert_sent": False,
        "last_checked_at": None,
        "pricing_version": "1.0",
    }


def save_state(state: dict):
    """Save tracking state to file."""
    TRACKER_DIR.mkdir(parents=True, exist_ok=True)
    STATE_FILE.write_text(json.dumps(state, indent=2, ensure_ascii=False))


def compute_costs(rows, pricing):
    """Compute costs for all sessions and return totals + by-model + by-day."""
    total_input = 0
    total_output = 0
    total_cost = 0.0
    model_costs = {}
    day_costs = {}
    session_details = []

    for row in rows:
        sid, title, model, in_tok, out_tok, est_cost, started_at, ended_at = row
        in_tok = in_tok or 0
        out_tok = out_tok or 0
        model = model or "unknown"

        cost = get_cost(model, in_tok, out_tok, pricing)

        total_input += in_tok
        total_output += out_tok
        total_cost += cost

        if model not in model_costs:
            model_costs[model] = {"input": 0, "output": 0, "cost": 0.0, "sessions": 0}
        model_costs[model]["input"] += in_tok
        model_costs[model]["output"] += out_tok
        model_costs[model]["cost"] += cost
        model_costs[model]["sessions"] += 1

        if started_at:
            day = datetime.fromtimestamp(started_at, tz=timezone.utc).strftime("%Y-%m-%d")
            if day not in day_costs:
                day_costs[day] = {"input": 0, "output": 0, "cost": 0.0, "sessions": 0}
            day_costs[day]["input"] += in_tok
            day_costs[day]["output"] += out_tok
            day_costs[day]["cost"] += cost
            day_costs[day]["sessions"] += 1

        session_details.append({
            "id": sid[:20],
            "title": (title or "")[:50],
            "model": model,
            "input": in_tok,
            "output": out_tok,
            "cost": round(cost, 6),
        })

    return {
        "total_input": total_input,
        "total_output": total_output,
        "total_cost": round(total_cost, 4),
        "by_model": model_costs,
        "by_day": day_costs,
        "session_details": session_details,
        "session_count": len(rows),
    }


def format_report(result):
    """Format a human-readable cost report."""
    lines = []
    lines.append("📊 **Hermes 费用报告**")
    lines.append("")
    lines.append(f"📋 总计: **{result['session_count']}** 个会话")
    lines.append(f"   Input tokens:  **{result['total_input']:,}**")
    lines.append(f"   Output tokens: **{result['total_output']:,}**")
    lines.append(f"   **总费用: ${result['total_cost']:.4f}**")
    lines.append("")

    lines.append("🤖 **按模型:**")
    for model, data in sorted(result["by_model"].items()):
        lines.append(f"   `{model}`: {data['sessions']} 会话, "
                     f"输入 {data['input']:,} / 输出 {data['output']:,} tok, "
                     f"**${data['cost']:.4f}**")
    lines.append("")

    days = sorted(result["by_day"].keys())
    if len(days) > 1:
        lines.append("📅 **按日期:**")
        for day in days:
            data = result["by_day"][day]
            lines.append(f"   `{day}`: {data['sessions']} 会话, ${data['cost']:.4f}")

    return "\n".join(lines)


def check_threshold(state: dict, current_cost: float) -> str | None:
    """Check if a new $1 threshold has been crossed. Returns alert message or None."""
    current_threshold = int(current_cost // ALERT_INTERVAL)
    last_threshold = state.get("last_alert_threshold", 0)

    if current_threshold > last_threshold:
        target = current_threshold
        dollar = target * ALERT_INTERVAL
        state["last_alert_threshold"] = target

        current_month = datetime.now().strftime("%Y-%m")
        if state.get("month") == current_month:
            state["month_cost_usd"] = round(
                state.get("month_cost_usd", 0) + (dollar - last_threshold * ALERT_INTERVAL), 4)
        else:
            state["month"] = current_month
            state["month_input_tokens"] = 0
            state["month_output_tokens"] = 0
            state["month_cost_usd"] = round(current_cost, 4)
            state["month_alert_sent"] = False

        return (
            f"⚠️ **费用预警**\n\n"
            f"Hermes 累计花费已达到 **${dollar:.0f}**！\n"
            f"当前总计: **${current_cost:.4f}**\n"
            f"本月已花费: **${state['month_cost_usd']:.4f}**\n\n"
            f"💡 输入「查询 Hermes 使用费用」查看明细。"
        )

    return None


def monthly_rollover(state: dict, result: dict) -> str | None:
    """Detect month rollover and return report."""
    current_month = datetime.now().strftime("%Y-%m")
    if state.get("month") and state["month"] != current_month:
        return (
            f"📆 **Hermes 月度账单 ({state['month']})**\n\n"
            f"总花费: **${result['total_cost']:.4f}**\n"
            f"Input tokens: {result['total_input']:,}\n"
            f"Output tokens: {result['total_output']:,}\n"
            f"共 {result['session_count']} 个会话\n\n"
            f"当前月度 ({current_month}) 已开始追踪。"
        )
    return None


def run_alert():
    """Check thresholds, return alert text if crossed. Silent if nothing to report."""
    pricing = load_pricing()
    rows = query_all_sessions()
    result = compute_costs(rows, pricing)
    state = load_state()

    state["total_input_tokens"] = result["total_input"]
    state["total_output_tokens"] = result["total_output"]
    state["total_cost_usd"] = result["total_cost"]
    state["last_checked_at"] = datetime.now().isoformat()

    # Check monthly rollover first
    monthly_msg = monthly_rollover(state, result)
    # Then check $1 threshold
    alert = check_threshold(state, result["total_cost"])

    save_state(state)

    if monthly_msg:
        print(monthly_msg)
        if alert:
            print("\n---\n" + alert)
        return
    if alert:
        print(alert)
        return


def main():
    if "--init" in sys.argv:
        pricing = load_pricing()
        rows = query_all_sessions()
        result = compute_costs(rows, pricing)
        state = load_state()
        state["total_input_tokens"] = result["total_input"]
        state["total_output_tokens"] = result["total_output"]
        state["total_cost_usd"] = result["total_cost"]
        state["last_alert_threshold"] = int(result["total_cost"] // ALERT_INTERVAL)
        current_month = datetime.now().strftime("%Y-%m")
        if state.get("month") != current_month:
            state["month"] = current_month
            state["month_input_tokens"] = 0
            state["month_output_tokens"] = 0
            state["month_cost_usd"] = 0.0
            state["month_alert_sent"] = False
        state["last_checked_at"] = datetime.now().isoformat()
        save_state(state)
        print(f"✅ 初始化完成 — 累计 ${result['total_cost']:.4f}，下次 $1 预警阈值: ${int(result['total_cost'] // ALERT_INTERVAL)}")
        return

    if "--alert" in sys.argv:
        run_alert()
        return

    if "--json" in sys.argv:
        pricing = load_pricing()
        rows = query_all_sessions()
        result = compute_costs(rows, pricing)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return

    # Default: print report
    pricing = load_pricing()
    rows = query_all_sessions()
    result = compute_costs(rows, pricing)
    print(format_report(result))
    current_threshold = int(result["total_cost"] // ALERT_INTERVAL)
    print(f"\n⏰ 下次 $1 预警: ${(current_threshold + 1) * ALERT_INTERVAL:.0f}")


if __name__ == "__main__":
    main()
