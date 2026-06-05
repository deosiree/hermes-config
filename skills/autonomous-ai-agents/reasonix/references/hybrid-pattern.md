# Hybrid Pattern: Reasonix + Hermes Tools

Reasonix runs in a sandboxed context — its `reasonix run` output can describe file operations but **cannot execute them** on the host filesystem. Use this hybrid pattern to get the best of both worlds.

## When to Use

- You need Reasonix's analysis/code generation but also need files written
- Creating new skill files, project scaffolding, or multi-file documents
- Any task where output must persist beyond the Reasonix session

## Pattern

### Step 1: Generate content with Reasonix

```bash
/rr.sh 'Analyze the codebase and generate a plan. Output the plan as text.'
```

### Step 2: Execute file writes with Hermes tools

```bash
# Extract the generated content from Reasonix output
# Then use Hermes' write_file / patch tools directly
write_file(path="target/path", content="...generated content...")
```

## Real Example: Creating a Skill File

```bash
# 1. Reasonix generates the structure and content
reasonix_result=$(/tmp/rr.sh 'Create a SKILL.md...')

# 2. You extract and execute the actual writes
write_file(path="/path/to/skill/SKILL.md", content="...")
mkdir -p /path/to/skill/references
write_file(path="/path/to/skill/references/guide.md", content="...")
```

## Real Example: Plan Generation (this session)

```
# 1. Reasonix generates the plan (one-shot, reliable)
terminal(command="reasonix run 'Create a plan for ...'", timeout=300)

# 2. Capture stdout — Reasonix returned the full plan as text
# 3. Persist with Hermes write_file — Reasonix cannot write files
write_file(path="/root/.hermes/plans/plan.md", content="<stdout content>")
```

**Key insight**: This pattern works because `reasonix run` is non-interactive — it processes the task, prints results, and exits. No tmux, no PTY quirks, no buffer issues. The agent just needs to capture stdout and reroute it to `write_file`.

## Wrapper Script Template

## Why Not Just Use Reasonix Alone?

| Tool | Can generate content | Can write files | Best for |
|------|-------------------|----------------|----------|
| Reasonix `run` | ✅ Detailed analysis | ❌ Simulated only | Thinking, planning, reviewing |
| Hermes `write_file` | ✅ | ✅ | Creating, editing, persisting |
| Hybrid | ✅ | ✅ | Both |

## Wrapper Script Template

Save as `/tmp/rr.sh` for quick access:

```bash
#!/bin/bash
set -e
set -a; source /home/deii/.hermes/.env; set +a
cd /home/deii/cursor-config
exec reasonix run "$@"
```
