#!/bin/bash
# skill-increment.sh — Increment skill usage counts in skill-track.tsv
# Wrapper for skill-increment.py (bash-compatible for cron/aging.sh)
# Usage: skill-increment.sh <skill_name> [skill_name ...]

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
python3 "$SCRIPT_DIR/skill-increment.py" "$@"
