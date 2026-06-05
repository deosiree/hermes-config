---
name: cc-switch
description: "Manage the cc-switch desktop app's skill library — update skills from GitHub source repos, query the SQLite DB, sync symlinks to ~/.claude/skills/. Use when the user asks about cc-switch, updating skills, or syncing Claude Code skills."
version: 1.0.0
author: Hermes Agent
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [Claude-Code, Skill-Management, GitHub-Sync, Desktop-App]
    related_skills: [claude-code, codex, hermes-agent]
---

# cc-switch — Skill Library Management Guide

[cc-switch](https://github.com/cc-switch/cc-switch) is a desktop GUI app that manages AI agent skills across Claude Code, Codex, Gemini, OpenCode, and Hermes. It stores skills locally and symlinks them into each agent's skill directory.

## Architecture

```
~/.cc-switch/
├── cc-switch.db          # SQLite database — all skill metadata
├── settings.json         # App config (WebDAV sync, visible apps, language)
├── skills/               # ~284 skill directories (the actual skill files)
│   ├── agent-eval/
│   ├── api-design/
│   └── ...
├── backups/              # App backups
└── state-mutation.lock   # Concurrency guard

~/.claude/skills/         # Symlinks pointing into ~/.cc-switch/skills/
├── agent-eval -> ~/.cc-switch/skills/agent-eval
├── api-design -> ~/.cc-switch/skills/api-design
└── ...
```

## SQLite DB Schema (cc-switch.db)

### `skills` table — individual skills with source repo mapping

```sql
CREATE TABLE skills (
    id              TEXT PRIMARY KEY,   -- "owner/repo:path"
    name            TEXT,               -- Display name (can be Chinese)
    description     TEXT,               -- Skill description
    directory       TEXT,               -- Directory name under skills/
    repo_owner      TEXT,               -- GitHub owner
    repo_name       TEXT,               -- GitHub repo
    repo_branch     TEXT DEFAULT 'main',
    readme_url      TEXT,
    enabled_claude  BOOLEAN DEFAULT 0,
    enabled_codex   BOOLEAN DEFAULT 0,
    enabled_gemini  BOOLEAN DEFAULT 0,
    enabled_opencode BOOLEAN DEFAULT 0,
    enabled_hermes  BOOLEAN DEFAULT 0,
    installed_at    INTEGER DEFAULT 0,
    content_hash    TEXT,
    updated_at      INTEGER DEFAULT 0
);
```

### `skill_repos` table — registered GitHub source repos

```sql
CREATE TABLE skill_repos (
    owner   TEXT,           -- GitHub owner/org
    name    TEXT,           -- GitHub repo name
    branch  TEXT DEFAULT 'main',
    enabled BOOLEAN DEFAULT 1
);
```

**Key difference:** `skill_repos` lists ALL repos the app knows about (15 repos). `skills` lists individual skill directories, each mapped to a repo_owner/repo_name. Multiple skills can come from one repo (e.g., ~200 skills from `affaan-m/everything-claude-code`).

### Other tables
- `mcp_servers` — MCP server configs per platform
- `providers` / `provider_endpoints` — API providers per platform (Claude, Codex, Gemini)
- `proxy_config` / `proxy_request_logs` — API proxy routing
- `settings` — App settings (common configs, themes)
- `model_pricing` — Cost data for known models
- `session_log_sync` — Claude Code session log paths

## Known Source Repos (15 total)

| Owner | Repo | Branch | Size (clone) | Skill location in repo |
|-------|------|--------|:------------:|------------------------|
| affaan-m | everything-claude-code | HEAD | ~4.5M | `skills/<name>/` |
| deosiree | cursor-config | main | ~75M | `vue-skills/`, `dev-skills/`, root, etc. |
| deosiree | copilot-custom-prompts-skills | main | ~544K | root (`<name>/`) |
| deosiree | copilot-custom-prompts | main | ~344K | `.md` prompt files (skills use `copilot-custom-prompts-skills`) |
| jackwener | OpenCLI | main | ~23M | `skills/<name>/` or root `<name>/` |
| obra | superpowers | main | ~2.0M | `skills/<name>/` |
| alchaincyf | darwin-skill | master | ~9.0M | root (single skill) |
| alchaincyf | elon-musk-skill | main | ~11M | root (single skill) |
| alchaincyf | feynman-skill | main | ~516K | root (single skill) |
| anthropics | skills | main | ~15M | `skills/<name>/` |
| vercel-labs | skills | main | ~1.3M | `skills/<name>/` |
| nicobailon | visual-explainer | main | ~3.1M | root (single skill/plugin) |
| JimLiu | baoyu-skills | main | ~54M | `packages/<name>/` |
| ComposioHQ | awesome-claude-skills | master | ~21M | root (`<name>/`) |
| cexll | myclaude | master | ~3.1M | root (`<name>/`) |

## Hermes 集成工作流

cc-switch 可以管理 Hermes 的 skills 库。完整集成流程：

### 1. 启用所有 skills 的 Hermes 开关

```bash
python3 -c "
import sqlite3
conn = sqlite3.connect('$HOME/.cc-switch/cc-switch.db')
conn.execute('UPDATE skills SET enabled_hermes=1, updated_at=0')
conn.commit()
print('Done — all skills enabled for Hermes')
"
```

### 2. 同步到 Hermes 目录

```bash
~/.local/bin/cc-switch skills sync --app hermes
```

这会从 `~/.cc-switch/skills/` 把标记为 Hermes 启用的 skill 文件同步到 `~/.hermes/skills/`。

### 3. 可选：配置 external_dirs

如果不想用文件复制，可以让 Hermes 直接读取 cc-switch 目录：

```yaml
# ~/.hermes/config.yaml
skills:
  external_dirs:
    - /home/deii/.cc-switch/skills
```

注意：此方法需要重启 Hermes 会话后生效，且重复目录下的同名 skill 可能冲突。

### 4. 验证

```bash
# 对比 Hermes 和 cc-switch 的 skills
comm -12 <(ls ~/.hermes/skills/ | sort) <(ls ~/.cc-switch/skills/ | sort) | wc -l
echo "Hermes total: $(ls ~/.hermes/skills/ | wc -l)"
echo "cc-switch total: $(ls ~/.cc-switch/skills/ | wc -l)"
```

### 已知：部分源仓库产生产生 0 个实际 skills

以下仓库在 cc-switch DB 中有记录，但**不会产出实际 SKILL.md 文件**：

- `ComposioHQ/awesome-claude-skills` (63k⭐) — 这是一个 awesome-list，只有 README 链接列表，没有实际 SKILL.md 文件
- `JimLiu/baoyu-skills` — 技能存放在 `packages/<name>/` 子目录中，可能未被正确扫描
- `anthropics/skills` — 官方 Anthropic skills，应在 `skills/<name>/` 下，可能 DB 同步不完整
- `cexll/myclaude` — 来源不明，可能是个人收藏夹

当在 DB 中看到某个 repo 的 count=0 时：
1. 检查 repo 的实际目录结构（是否在子目录如 `packages/`、`skills/` 下）
2. 如果是 awesome-list（只有 README），直接标记为"不产出技能"

## Updating All Skills from GitHub

> ⚠️ 注意：`cc-switch skills sync --app hermes` 只是从本地 `~/.cc-switch/skills/` 同步到 `~/.hermes/skills/`。要**从 GitHub 拉取最新版本**，仍需运行 update-from-github.sh。

Use the re-runnable sync script:

```bash
bash ~/.hermes/skills/autonomous-ai-agents/cc-switch/scripts/update-from-github.sh
```

This script:
1. Clones or pulls all 15 source repos (shallow clones with `--depth 1`)
2. Queries `cc-switch.db` for the complete skill-to-repo mapping
3. Rsyncs updated skill files into `~/.cc-switch/skills/<directory>/`

It correctly handles all repo-specific path structures (cursor-config's multi-subdir layout, OpenCLI's root vs `skills/` vs `clis/`, single-skill repos like darwin-skill, etc.).

Pass `--dry-run` to preview without copying:

```bash
bash ~/.hermes/skills/autonomous-ai-agents/cc-switch/scripts/update-from-github.sh --dry-run
```

Dependencies: `git`, `rsync`, `python3` (stdlib sqlite3).

For incremental updates (only re-clone repos that have new commits), the script uses `git pull --ff-only` when the clone directory already exists.

## Settings File (`settings.json`)

Key fields:
- `skillSyncMethod`: `"auto"` — how skills sync to agent dirs
- `webdavSync`: WebDAV sync to 坚果云 (Jianguoyun) for cross-machine backup
  - `baseUrl`: `https://dav.jianguoyun.com/dav`
  - `remoteRoot`: `"cc-switch-sync"`
  - `autoSync`: `false` by default
- `visibleApps`: which AI agent CLIs are enabled (claude, codex, gemini, opencode, hermes)
- `language`: `"zh"` — UI language
- `launchOnStartup`: auto-start on system boot

## Settings Priority (Claude Code)

Claude Code loads settings from:
1. CLI flags (highest priority)
2. `.claude/settings.local.json` (personal, gitignored)
3. `.claude/settings.json` (project, git-tracked)
4. `~/.claude/settings.json` (user global)

cc-switch reads/writes the global `~/.claude/settings.json`.

## Pitfalls

1. **cc-switch binary is a compiled ELF** — at `~/.local/bin/cc-switch`, ~15MB static-pie linked. It's a desktop GUI app, not a CLI tool. Cannot be invoked from Hermes terminal for skill operations.
2. **No `.git` dirs in `~/.cc-switch/skills/`** — skills are flat file copies, not git repos. You must clone source repos separately to update.
3. **Only ~92 of ~284 skills map to public GitHub repos** — the rest are user-created local skills with no upstream repo.
4. **Directory name mismatch** — the `directory` field in DB may differ from the skill's display `name`. Always use `directory` when syncing files, not `name`.
5. **Large repos** — `cursor-config` (~75MB) and `baoyu-skills` (~54MB) take time to clone. Use `--depth 1`.
6. **`HEAD` branch** — some repos use `HEAD` as branch (no explicit branch). Try `main` as fallback.
7. **Symlinks go stale** — if a skill directory is removed from `~/.cc-switch/skills/`, the corresponding symlink in `~/.claude/skills/` becomes a broken link. Clean up with: `find ~/.claude/skills/ -xtype l -delete`
8. **WebDAV sync is manual** — `autoSync: false` by default. User must trigger sync from the app GUI.
9. **Backslash in paths** — DB may store Windows-style paths with `\\\\` (e.g., `clis\\\\antigravity`). Convert to `/` for Linux.
10. **DB skills with no matching source directory** — Some skills registered in `cc-switch.db` may have been removed upstream or stored under a different name. During bulk sync, these produce `⚠ SRC MISSING` warnings. Handle gracefully: log and skip, don't abort the whole sync. Example from deosiree/cursor-config: `codex-session-watchdog` (moved to different repo), `smart-search` (removed from OpenCLI).
