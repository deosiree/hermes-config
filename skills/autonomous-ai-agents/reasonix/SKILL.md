---
name: reasonix
description: "Delegate coding to Reasonix CLI (DeepSeek-native coding agent). One-shot tasks via `reasonix run`, interactive sessions via tmux, and ACP integration."
version: 1.0.0
author: deii
platforms: [linux, macos, windows]
tags:
  - Coding-Agent
  - Reasonix
  - DeepSeek
  - Code-Review
  - Refactoring
  - PTY
  - Automation
related_skills:
  - claude-code
  - codex
  - hermes-agent
  - opencode
---

# Reasonix — Hermes Orchestration Guide

Delegate coding tasks to [Reasonix](https://github.com/esengine/DeepSeek-Reasonix) (DeepSeek-native AI coding agent CLI) via the Hermes terminal. Reasonix is a single static Go binary optimized around DeepSeek's prefix cache for low-cost long sessions.

## Prerequisites

- **Install:** `npm install -g reasonix@0.53` (Go binary from v0.53+; 0.x is legacy TS)
- **Auth:** `DEEPSEEK_API_KEY` from Hermes `.env` → see `references/deepseek-auth.md` for setup
- **Version:** Requires v0.53+ (`reasonix --version`)
- **Health:** `reasonix doctor`
- **Config default:** `~/.config/reasonix/config.toml` (deepseek-v4-flash, mode=allow)
- **Template config:** `templates/reasonix.toml` (for per-project customization)

## Two Orchestration Modes

### Mode 1: `reasonix run` — Non-Interactive (PREFERRED)

One-shot task, returns result, exits. No PTY needed.

```bash
terminal(command="reasonix run 'Add error handling to all API calls in src/'", workdir="/path/to/project", timeout=120)
```

**When to use:**
- One-shot coding tasks
- Bug fixes, feature additions, refactoring
- CI/CD automation
- Piped input: `cat file | reasonix run "analyze this"`

### Mode 2: Interactive PTY via tmux — Multi-Turn Sessions

Full conversational REPL with slash commands. Requires tmux.

```bash
# Start session
terminal(command="tmux new-session -d -s reasonix-session -x 140 -y 40")
terminal(command="tmux send-keys -t reasonix-session 'cd /path/to/project && reasonix code' Enter")

# Wait for startup, then prompt
terminal(command="sleep 5 && tmux send-keys -t reasonix-session 'Implement the auth module' Enter")

# Monitor
terminal(command="sleep 15 && tmux capture-pane -t reasonix-session -p -S -50")

# Follow-up
terminal(command="tmux send-keys -t reasonix-session 'Now add unit tests' Enter")

# Exit
terminal(command="tmux send-keys -t reasonix-session '/exit' Enter && sleep 1 && tmux kill-session -t reasonix-session")
```

## CLI Reference

| Command | Purpose |
|---------|---------|
| `reasonix run <task>` | Non-interactive one-shot task (recommended for automation) |
| `reasonix chat` | Interactive Ink TUI with live cache/cost panel |
| `reasonix code [dir]` | Code-editing chat — filesystem tools, V4-Flash baseline |
| `reasonix setup` | Interactive config wizard |
| `reasonix acp` | Run as ACP agent on stdio NDJSON JSON-RPC |
| `reasonix doctor` | Health check |
| `reasonix stats [transcript]` | Usage dashboard |
| `reasonix --continue` | Resume most recent session |

### ACP Integration (Advanced)

Reasonix supports Agent Client Protocol (ACP) — stdio JSON-RPC:

```bash
terminal(command="reasonix acp", timeout=300, pty=true)
```

This lets Hermes delegate tasks to Reasonix as a subagent with structured I/O.

## Usage Examples

### Quick Code Review
```bash
terminal(command="cd /path/to/repo && git diff main...feature | reasonix run 'Review this diff for bugs and security issues'", timeout=60)
```

### Refactor a Module
```bash
terminal(command="reasonix run 'Refactor src/auth.py to use JWT tokens. Add proper error handling.'", workdir="/path/to/project", timeout=180)
```

## Skill Files

| File | Purpose |
|------|---------|
| `references/deepseek-auth.md` | API key setup — inherit from Hermes or configure standalone |
| `references/hybrid-pattern.md` | How to combine Reasonix content generation with Hermes file tools (Reasonix cannot write files) |
| `templates/reasonix.toml` | Starter project config — copy to project root and customize |

## Pitfalls

1. **DeepSeek API key travels via env** — `DEEPSEEK_API_KEY` must be set. In Hermes context it's inherited from `~/.hermes/.env` automatically via the service/shared environment. New terminals may need the env re-sourced. See `references/deepseek-auth.md` for all three setup options (symlink, copy, profile).
2. **`reasonix run` is fully autonomous** — no confirmations, no `--max-turns`. Set terminal timeout to cap cost.
3. **`reasonix acp` (stdio JSON-RPC)** — for Hermes subagent delegation. Launch with `terminal(command="reasonix acp", timeout=300, pty=true)`. Handles structured task I/O over NDJSON.
4. **Config precedence** — `./reasonix.toml` > `~/.config/reasonix/config.toml` > built-in defaults. Per-project config wins.
5. **`reasonix code` defaults to v4-flash** — cost-effective for most tasks. Run `reasonix run --model mimo-pro "task"` for heavier work.
6. **Language auto-detection** — Reasonix auto-detects `$LANG` / `$REASONIX_LANG`. Set `language = "zh"` in config to force Chinese.
7. **Cache stability** — Reasonix is designed for long-running sessions. `/compact` and `/new` manage context. First-turn cache warm-up (~$0.0003) is normal.
8. **`reasonix run` tool calls are SIMULATED** — When Reasonix outputs `<invoke name="write_file">` etc. in its response, it is a SIMULATION in the output text, NOT an actual file write. Reasonix runs in a sandboxed context and cannot write to the host filesystem. Use the **hybrid pattern**: let Reasonix generate content/plans in its output text, then extract and execute file operations using Hermes' own tools.
9. **Reliable API key export from script** — `set -a; source ~/.hermes/.env; set +a` in a Bash wrapper script is the only reliably working method (see `references/deepseek-auth.md` Option 2). Symlinking `.env` to `~/.config/reasonix/.env` does NOT work for `reasonix run` invocations.
10. **tmux send-keys submission quirk** — When sending commands to a running `reasonix code` session via `tmux send-keys`, the text may appear at the prompt but not submit even with `Enter`. Always include a `sleep` (≥1s) between `send-keys 'text'` and `send-keys Enter` as separate commands. If the prompt text persists, kill and restart the tmux session.

11. **Hermes `process()` tools are unreliable for `reasonix code` (pty + background)** — Starting `reasonix code` via `terminal(command="reasonix code", pty=true, background=true)` and sending text through `process(action='write'/'submit')` is fragile. The text gets pasted into Reasonix's prompt line but often fails to trigger a response — the UI shows a pasted indicator (`📋 pasted N lines`) but the model never acts on it. This is because Hermes' PTY layer doesn't handle Reasonix's terminal UI buffer correctly. **Workaround: never use this approach.** Use `reasonix run` instead for any automation/scripting need.

12. **`reasonix run` output capture → Hermes file write** — When `reasonix run` generates content (plans, code, analysis) that needs to be saved to a file, remember: Reasonix cannot write to the host filesystem (pitfall #8). Always capture the `reasonix run` stdout output, then use Hernes' `write_file` tool to persist it. This is the reliable pattern:
    ```
    # Step 1: Reasonix generates content
    terminal(command="reasonix run 'Write a plan for X'", timeout=120)
    # Step 2: Read stdout, call write_file to persist
    write_file(path="/path/to/output.md", content="...")
    ```
