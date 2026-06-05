#!/bin/bash
# Hermes Cost Watchdog
# Called by cron every 6 hours. Checks $1 thresholds and monthly rollover.
# Stdout is delivered verbatim to the user (no_agent mode).

SCRIPT="$HOME/.hermes/skills/devops/llm-cost-tracking/scripts/track-cost.py"

# Run alert check
ALERT_OUTPUT=$("$SCRIPT" --alert 2>&1)
ALERT_EXIT=$?

if [ $ALERT_EXIT -ne 0 ]; then
    echo "⚠️ 费用追踪出错: $ALERT_OUTPUT"
    exit 1
fi

# Check if there's an actual alert (non-empty and contains warning emoji)
if echo "$ALERT_OUTPUT" | grep -q "⚠️\|📆"; then
    echo "$ALERT_OUTPUT"
    echo ""
    echo "---"
    echo "运行 `$SCRIPT` 查看完整费用报告。"
fi

# Silent exit = nothing to report (no threshold crossed)
exit 0
