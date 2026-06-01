#!/bin/bash
# Hermes Cost Watchdog — called by cron every 6h
# Stdout delivered verbatim (no_agent mode). Empty output = nothing to report.
SCRIPT="$HOME/.hermes/skills/devops/llm-cost-tracking/scripts/track-cost.py"
ALERT_OUTPUT=$("$SCRIPT" --alert 2>&1) || {
    echo "⚠️ 费用追踪出错: $ALERT_OUTPUT"; exit 1
}
if echo "$ALERT_OUTPUT" | grep -q "⚠️\|📆"; then
    echo "$ALERT_OUTPUT"
    echo ""
    echo "---"
    echo "运行 $SCRIPT 查看完整费用报告。"
fi
exit 0
