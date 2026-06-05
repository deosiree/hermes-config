# Web Clipping to Obsidian Vault

Clip any web page to the Obsidian Vault Clippings directory using curl + Python (stdlib only, no extra packages).

## Vault Path

The Obsidian vault lives at `/mnt/d/FILE/Obsidian Vault/` (WSL mount of Windows D: drive). Clippings go to `/mnt/d/FILE/Obsidian Vault/Clippings/`.

## Quick Method: curl + Python

```bash
URL="https://example.com/article"

# 1. Download HTML
curl -s -L -H "User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36" \
  -H "Accept: text/html,application/xhtml+xml" \
  "$URL" -o /tmp/clip.html

# 2. Extract with Python
python3 << 'PYEOF'
import re, html, os
from datetime import date
from pathlib import Path

with open('/tmp/clip.html', 'r', encoding='utf-8', errors='replace') as f:
    c = f.read()

# Title extraction (prioritize WeChat, then og:title, then <title>)
title = ''
for pat in [r'var msg_title = ["\'](.*?)["\']', r'og:title.*?content="(.*?)"',
            r'<title>(.*?)</title>', r'<h1[^>]*>(.*?)</h1>']:
    m = re.search(pat, c, re.DOTALL)
    if m and m.group(1).strip(): title = html.unescape(m.group(1).strip()); break

# Body extraction (prioritize WeChat js_content)
inner = ''
for div_id in ['js_content', 'article-content', 'article', 'content', 'main']:
    m = re.search(r'id="' + div_id + r'"[^>]*>(.*?)</div>', c, re.DOTALL)
    if m: inner = m.group(1); break
if not inner:
    m = re.search(r'<body[^>]*>(.*?)</body>', c, re.DOTALL)
    inner = m.group(1) if m else c

# Clean HTML to Markdown-style text
inner = re.sub(r'<br\s*/?>', '\n', inner)
inner = re.sub(r'<p[^>]*>', '\n\n', inner)
inner = re.sub(r'</?p>', '', inner)
inner = re.sub(r'<strong[^>]*>', '**', inner); inner = re.sub(r'</strong>', '**', inner)
inner = re.sub(r'<[^>]+>', '', inner)
inner = html.unescape(inner)
inner = re.sub(r'\n{4,}', '\n\n', inner).strip()

if len(inner) < 100:
    print("⚠️  Content too short — may be a dynamic SPA page")

safe = re.sub(r'[\\/:*?"<>|]', '-', title)[:80]
vault_dir = Path("/mnt/d/FILE/Obsidian Vault/Clippings")
vault_dir.mkdir(parents=True, exist_ok=True)

note = f"""---
source: "{url}"
title: "{title}"
clipped: {date.today()}
tags: [clipped, web]
---

# {title}

{inner}

---
*原文链接：{url}*
"""

path = vault_dir / f"{safe}.md"
path.write_text(note, encoding='utf-8')
print(f"✅ Saved: {path}")
PYEOF
```

## WeChat Public Account Articles

For `mp.weixin.qq.com` URLs:
- Title is in `var msg_title = '...'`
- Author is in `var msg_author = '...'`
- Body is in `<div id="js_content">`
- Some articles need a redirect with `poc_token` — retry with browser if curl returns captcha

## Support Files

A complete Python extraction script with CLI interface lives at:
`common-skills/探索skills/feature-skills/Obsidian-剪藏网页/references/clip_web.py`

Usage:
```bash
python3 clip_web.py <URL> [-o <output_dir>]
```

## Pitfalls

| Issue | Symptom | Fix |
|-------|---------|-----|
| WeChat captcha | curl returns 验证页面 | Use browser_navigate instead (dynamic rendering) |
| SPA empty body | Extracted text < 100 chars | Switch to browser tools for JS-rendered pages |
| Encoding garbled | Chinese text is mojibake | Use `errors='replace'` or detect charset from HTTP headers |
| Spaces in vault path | Shell splits the path | Always use double quotes, or handle entirely in Python |
| Title with `/` | Creates subdirectory | Replace `/` with `-` in filename |
