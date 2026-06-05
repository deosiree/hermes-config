---
name: hermes-personality-setup
description: "Configure and troubleshoot Hermes multi-identity personality system — ensure system_prompt matches display.personality, fix称呼 mismatches, verify with test-multi-identity.py."
version: 1.0.0
author: Hermes Agent
---

# Hermes Personality Setup

Configure and troubleshoot the Hermes multi-identity personality system. Covers diagnosing and fixing `system_prompt` vs `display.personality` mismatches that cause the agent to use the wrong form of address.

## Trigger words

`身份切换`、`人格`、`personality`、`多身份`、`称呼不对`、`切换身份`、`叫我XX`、`叫错了`

## How the multi-identity system works

Hermes supports multiple named personalities. Each new session loads the default personality specified by `display.personality`, using its text from the `agent.personalities` dict.

The load order is:
1. `system_prompt` (agent config) — **this is what actually lands in the system message**
2. `personalities.<name>` — personality presets stored in config
3. `display.personality` — which preset to apply by default

**Critical pitfall:** `system_prompt` CAN override `display.personality`. If you set `display.personality = 全栈开发` but `system_prompt` still contains the old 学习助手 text, every new session starts with 学习助手's称呼 regardless of the personality setting.

## Diagnosis

### Quick check

```bash
python3 ~/.hermes/scripts/test-multi-identity.py
```

Key items in the report:

| Check | What it means |
|-------|--------------|
| Stage 2: `display.personality = XXX` | The default personality |
| Stage 6: `system_prompt 与 XXX personality 一致` | **The critical check** — if this fails,称呼 will be wrong |
| Stage 1: unicode escape warning | **False positive** — kawaii/catgirl personalities use `\uXXXX` in YAML double-quoted strings, which decode correctly at runtime. Ignore this. |

### Manual diagnosis

```bash
cd ~/.hermes && python3 -c "
import yaml
with open('config.yaml') as f:
    cfg = yaml.safe_load(f)
sp = cfg.get('agent', {}).get('system_prompt', 'NOT FOUND')
dp = cfg.get('display', {}).get('personality', 'NOT FOUND')
p = cfg.get('agent', {}).get('personalities', {}).get(dp, 'NOT FOUND')
print(f'display.personality  = {dp}')
print(f'system_prompt (first 80) = {sp[:80]}')
print(f'personality (first 80)   = {p[:80]}')
"
```

If `system_prompt` text ≠ `personalities.<display.personality>` text, you have a mismatch.

## Fix

**Always use `hermes config set` — never write to config.yaml directly with Python/scripts.**

### 1. Set the display personality (if wrong)

```bash
hermes config set personality 全栈开发
```

### 2. Fix system_prompt to match

```bash
hermes config set agent.system_prompt 'Call the user "蛋工" (Egg Worker). You are a senior full-stack developer with deep expertise in frontend (Vue/React), backend (FastAPI/Node.js), DevOps, database design, and system architecture. Be direct and practical. Prefer real code over abstract theory. Consider performance, security, and maintainability. Suggest multiple approaches with trade-offs. When reviewing code, be constructive and specific.'
```

### 3. Verify

```bash
python3 ~/.hermes/scripts/test-multi-identity.py
```

Look for: `✅ system_prompt 与 全栈开发 personality 一致`

### 4. Apply to a running session

The fix takes effect on **new sessions only**. To apply immediately in a current session:

```
/new
```

Or use `/personality` commands:
- `/personality 全栈开发` → switches current session
- `/personality none` → clears override, reverts to default

---

## Identity table (this user)

| Personality | 称呼 | Usage |
|-------------|------|-------|
| 学习助手 | 这位同学 | Patient learning assistant |
| 全栈开发 | 蛋工 | Senior full-stack developer |
| 办公助手 | 蛋总 | Office productivity assistant |
| 金点子 | 缪斯 | Creative ideation expert |

---

## Known false positives

### Unicode escape detection in test-multi-identity.py

The test script reads config.yaml as raw text and flags any `\uXXXX` sequences as "可能切换失败". However, in YAML **double-quoted strings**, `\u25D5` is the valid escape for `◕`. The kawaii/catgirl personalities use these for emoji characters. **This is a false positive** — the actual values decode correctly at runtime.

If this bothers you, fix the test script by checking the YAML-parsed values instead of raw text:

In `~/.hermes/scripts/test-multi-identity.py`, replace:
```python
if re.search(r'\\u[0-9a-fA-F]{4}', raw):
    fail("存在 unicode 转义序列（如 \\u5168...），可能切换失败!")
else:
    ok("无 unicode 转义问题")
```
With:
```python
# Only flag unicode escapes OUTSIDE YAML double-quoted string values
# YAML double-quoted strings in config.yaml properly decode \uXXXX
clean = re.sub(r'"[^"]*"', '', raw)
if re.search(r'\\u[0-9a-fA-F]{4}', clean):
    fail("存在 unicode 转义序列（如 \\u5168...），可能切换失败!")
else:
    ok("无 unicode 转义问题")
```

## Pitfalls

- **NEVER write to config.yaml with raw Python file operations.** `hermes config set` is the only safe way — it validates YAML structure and won't corrupt the file. Direct Python writes can orphan continuation lines and break the entire config.
- **system_prompt in agent dict vs top-level.** `hermes config set system_prompt` puts it at the top level. `hermes config set agent.system_prompt` puts it inside the agent section (where it belongs). Always use the nested path.
- **A new session is required** for personality changes to take full effect — `/new` or `/personality <name>`.
- **The test script's unicode escape warning is a false positive.** Don't treat it as a real failure.
- **Multiple system_prompt entries** can exist in config.yaml after repeated `hermes config set` calls — the last one wins, but only the one inside the `agent:` block matters. Run `grep -n "system_prompt" ~/.hermes/config.yaml` to check for duplicates.

## Verification

```bash
# Full test suite
python3 ~/.hermes/scripts/test-multi-identity.py

# Quick config check only
cd ~/.hermes && python3 -c "
import yaml
with open('config.yaml') as f:
    cfg = yaml.safe_load(f)
sp = cfg.get('agent', {}).get('system_prompt', 'MISSING')
dp = cfg.get('display', {}).get('personality', 'MISSING')
print(f'OK: {dp} -> {sp[:40]}...')
if not sp.startswith('Call the'):
    print('WARNING: system_prompt may be wrong')
"
```
