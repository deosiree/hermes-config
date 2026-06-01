# cc-switch DB Schema Reference

Database: `~/.cc-switch/cc-switch.db` (SQLite)

## Tables

### skills
Primary table mapping individual skills to their source repos and enabled platforms.

| Column | Type | Notes |
|--------|------|-------|
| id | TEXT PK | `"owner/repo:path"` format |
| name | TEXT | Display name (may be Chinese, e.g. "写成推文格式") |
| description | TEXT | Skill description |
| directory | TEXT | Actual dir name under `~/.cc-switch/skills/` (USE THIS for file ops, not `name`) |
| repo_owner | TEXT | GitHub owner |
| repo_name | TEXT | GitHub repo |
| repo_branch | TEXT | Default `'main'` |
| readme_url | TEXT | GitHub blob URL |
| enabled_claude | BOOLEAN | `0` or `1` |
| enabled_codex | BOOLEAN | `0` or `1` |
| enabled_gemini | BOOLEAN | `0` or `1` |
| enabled_opencode | BOOLEAN | `0` or `1` |
| enabled_hermes | BOOLEAN | `0` or `1` |
| installed_at | INTEGER | Unix timestamp |
| content_hash | TEXT | Nullable |
| updated_at | INTEGER | Unix timestamp |

### skill_repos
Registered GitHub source repos.

| Column | Type | Notes |
|--------|------|-------|
| owner | TEXT PK | GitHub owner/org |
| name | TEXT PK | GitHub repo name |
| branch | TEXT | Default `'main'`, may be `'master'` or `'HEAD'` |
| enabled | BOOLEAN | `1` = enabled |

### providers
API provider configs per platform.

| Column | Type | Notes |
|--------|------|-------|
| id | TEXT | e.g. `'default'`, `'claude-official'` |
| app_type | TEXT | `'claude'`, `'codex'`, `'gemini'`, `'opencode'` |
| name | TEXT | Display name |
| settings_config | TEXT | JSON with auth tokens, endpoints |
| website_url | TEXT | |
| category | TEXT | `'official'`, `'custom'` |
| is_current | BOOLEAN | Is this the active provider |
| cost_multiplier | TEXT | Price factor (e.g. `'1.0'`) |

### proxy_config
API proxy routing configs per platform.

| Column | Type | Notes |
|--------|------|-------|
| app_type | TEXT PK | `'claude'`, `'codex'`, `'gemini'` |
| proxy_enabled | BOOLEAN | |
| listen_port | INTEGER | Default `15721` |
| auto_failover_enabled | BOOLEAN | |
| circuit_* | * | Circuit breaker settings |

### settings
Key-value store for app config.

Example keys: `'official_providers_seeded'`, `'common_config_claude'`, `'common_config_codex'`

### model_pricing
Cost data per model.

| Column | Type |
|--------|------|
| model_id | TEXT PK |
| display_name | TEXT |
| input_cost_per_million | TEXT |
| output_cost_per_million | TEXT |
| cache_read_cost_per_million | TEXT |
| cache_creation_cost_per_million | TEXT |

### mcp_servers
MCP server configs, scoped per platform (`enabled_claude`, `enabled_codex`, etc.).

### Other tables
- `provider_endpoints` — Custom endpoint URLs per provider
- `provider_health` — Health check results
- `proxy_live_backup` — Config backups before live takeover
- `proxy_request_logs` — Usage logs (tokens, cost, latency)
- `session_log_sync` — Claude Code session log file paths (Windows paths stored)
- `usage_daily_rollups` — Aggregated daily usage
- `stream_check_logs` — Streaming health checks
- `sqlite_sequence` — Auto-increment counters

## Sample queries

```sql
-- All enabled skills for Claude Code
SELECT name, directory FROM skills WHERE enabled_claude = 1;

-- Skills from a specific repo
SELECT name, directory FROM skills WHERE repo_owner = 'affaan-m' AND repo_name = 'everything-claude-code';

-- All source repos
SELECT * FROM skill_repos WHERE enabled = 1;

-- Skills not mapped to any repo (user-created local skills)
SELECT name, directory FROM skills WHERE repo_owner IS NULL OR repo_owner = '';
```
