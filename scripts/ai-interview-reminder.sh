#!/bin/bash
# ai-interview-coach daily reminder
VAULT="/mnt/c/Documents/Repertory/Hermes-Obsidian/AI面试/01-学习计划.md"
TODAY=$(date +"%m/%d")
TODAY_STRIPPED=${TODAY#0}
if grep -q "| $TODAY_STRIPPED |" "$VAULT" 2>/dev/null; then
    echo "今日已学习 ✅"
else
    echo "提醒：今天的面试学习还没开始哦，快去练习吧！ 💪"
fi
