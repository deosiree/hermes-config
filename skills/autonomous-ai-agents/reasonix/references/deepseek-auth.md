# DeepSeek API Key Setup for Reasonix

Reasonix loads the DeepSeek API key from the environment via `api_key_env = "DEEPSEEK_API_KEY"` (set in `reasonix.toml` or `~/.config/reasonix/config.toml`).

## Default Config (auto-created by `reasonix setup`)

```
~/.config/reasonix/config.toml    # User-level config
```

## Key Resolution Order

1. **Environment variable** `DEEPSEEK_API_KEY` — checked at runtime
2. **`.env` file** in the Reasonix config directory (`~/.config/reasonix/.env`)

## Hermes Integration

The DeekSeek API key is already stored in `~/.hermes/.env` as:
```
DEEPSEEK_API_KEY=sk-...
```

To make it available to Reasonix automatically:

**Option A: Symlink (recommended)**
```bash
ln -sf ~/.hermes/.env ~/.config/reasonix/.env
```

**Option B: Copy key value**
```bash
grep '^DEEPSEEK_API_KEY=' ~/.hermes/.env > ~/.config/reasonix/.env
```

**Option C: Add to shell profile**
```bash
echo 'export $(grep "^DEEPSEEK_API_KEY=" ~/.hermes/.env)' >> ~/.bashrc
```

## Verification

```bash
reasonix doctor          # check all deps
reasonix run "hi"        # quick smoke test
```

Expected output:
```
— turns:1 cache:0.0% cost:$0.0003xx save-vs-claude:95.5%
```

If `DEEPSEEK_API_KEY is not set` appears, the key isn't reaching Reasonix — run one of the options above.
