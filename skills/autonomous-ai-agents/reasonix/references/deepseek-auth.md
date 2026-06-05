# DeepSeek API Key — Reasonix Auth Setup

Reasonix needs `DEEPSEEK_API_KEY` to operate. Three setup options:

## Option 1: Symlink Hermes .env (Recommended)

```bash
ln -sf ~/.hermes/.env ~/.config/reasonix/.env
```

Reasonix reads `.env` from its config directory automatically when `api_key_env` is set in `config.toml`.

**Note:** This does NOT work for `reasonix run` launched from a script — Reasonix will report `api key not set`. For script-based invocation, use the source approach below.

## Option 2: Source Hermes .env in a wrapper script (script-safe)

Create a helper script that sources Hermes' environment before calling Reasonix:

```bash
#!/bin/bash
set -e
set -a; source /home/deii/.hermes/.env; set +a
cd /path/to/project
exec reasonix run "$@"
```

Use it:
```bash
/path/to/rr.sh 'your task description'
```

This is the most reliable method for automation scripts and cron jobs.

## Option 3: Copy key to Reasonix .env

```bash
grep '^DEEPSEEK_API_KEY=*** ~/.hermes/.env > ~/.config/reasonix/.env
```

## Option 4: Add to shell profile

```bash
echo 'export DEEPSEEK_API_KEY=*** ~/.bashrc
```

## Verify

```bash
reasonix run "Reply OK"
# → Should print "OK" with cost line
```

## Config Reference

`~/.config/reasonix/config.toml`:
```toml
default_model = "deepseek-flash"

[[providers]]
name        = "deepseek-flash"
kind        = "openai"
base_url    = "https://api.deepseek.com"
model       = "deepseek-v4-flash"
api_key_env = "DEEPSEEK_API_KEY"

[tools]
enabled = []

[permissions]
mode = "allow"
```
