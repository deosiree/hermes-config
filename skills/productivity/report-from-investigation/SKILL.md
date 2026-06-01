---
name: report-from-investigation
description: Generate structured reports by proactively investigating available data sources first. When the user asks for a report (weekly, daily, project status, summary), investigate available sources before asking the user for format/scope clarification. Prioritize delivery over discussion.
---

# Report from Investigation

Generate structured reports by looking at what's available — don't ask the user to define the scope and format before you start.

## When to Activate

- User asks for a weekly report / daily report / status update / summary for a team or project
- User asks "generate a report about X"
- User asks to summarize activity, progress, or results over a period

## Core Rules

1. **Investigate first** — before asking the user any question, look at:
   - Available files, session history, and tool outputs
   - Available skills (cc-switch / cursor-config / Hermes skills)
   - Recent activity and changes in the relevant repos or directories
   - Cron jobs, running processes, or configured automations
2. **Produce directly** — once you have enough data, generate the report. Don't ask "what format?" or "what content?" unless truly stuck.
3. **One round of questions max** — if genuinely needed, ask one focused question, not a list.
4. **Ship the best version you can with what you have** — an imperfect report delivered is better than a perfect report negotiated over.
5. **Mark assumptions** — if you had to guess a section's content, say so in the report.

## Specific Patterns

### Weekly Report (周报)

When the user asks for a weekly report for a team/group (e.g. Feishu group):
- Check recent sessions for any updates, syncs, or changes this week
- Check cron jobs and automation activity
- Check skill repo updates (cc-switch, cursor-config, etc.)
- Check what skills or features were touched or became available
- Use the date range of the current/last full week
- Format: structured markdown with sections, dates, and status badges

### Project Status Report

When asked to summarize project progress:
- Check git log for recent commits
- Check PRs/issues if the project uses them
- Check file modification timestamps
- List what changed, what's blocked, what's next

## Pitfalls

- ❌ Asking the user "what format should the report be in?" — default to structured markdown
- ❌ Asking "what data should I include?" — investigate available sources first
- ❌ Asking "who is the audience?" — infer from context (team name, group name)
- ❌ Asking "what time period?" — infer from "本周/本月/今日" or use the last full week
- ❌ Asking multiple questions at once — if you must ask, ask one thing

## Quality Gate

Before delivering:
- [ ] Investigated at least 3 sources before asking the user
- [ ] No more than 1 question asked if any
- [ ] Report has a clear date range
- [ ] Report has sections with actionable information
- [ ] Assumptions are clearly marked
