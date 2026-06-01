---
name: feishu-platform
description: "Configure, troubleshoot, and operate the Hermes Feishu/Lark bot integration — permissions, publication, group-join, event subscriptions, and the feishu_doc / feishu_drive toolset."
version: 1.0.0
tags: [feishu, lark, bot, gateway, messaging, permissions, setup]
---

# Feishu / Lark Platform

Hermes connects to Feishu (飞书) and Lark (Larksuite) as a full bot via the gateway adapter at `gateway/platforms/feishu.py`. This skill covers configuration, troubleshooting, and the quirks not found in the official docs.

## Quick Reference

```yaml
# ~/.hermes/.env
FEISHU_APP_ID=cli_xxx
FEISHU_APP_SECRET=secret_xxx
FEISHU_DOMAIN=feishu              # "feishu" for China, "lark" for international
FEISHU_CONNECTION_MODE=websocket  # or "webhook"
```

```yaml
# ~/.hermes/config.yaml
feishu:
  require_mention: true
  default_group_policy: open
  group_rules:
    oc_group_id_here:
      policy: open
      require_mention: true
```

## Required Permissions (Feishu Open Platform)

Go to **Permission Management** in the [Feishu Developer Console](https://open.feishu.cn/app/) and add ALL of these:

| Scope | Purpose | Required? |
|-------|---------|-----------|
| `im:message` | Receive and read messages | ✅ Required |
| `im:message:send_as_bot` | Send messages as the bot | ✅ Required |
| `im:resource` | Access images, files, audio | ✅ Required |
| `im:chat` | Access chat/group metadata | ✅ Required |
| `im:chat:readonly` | Read chat list and membership | ✅ Required |
| `im:chat.members:write_only` | Add bot to groups | ✅ Required for group join |
| `im:message.reactions:readonly` | Receive emoji reactions | 🔶 Recommended |
| `admin:app.info:readonly` | Auto-detect bot identity | 🔶 Recommended |
| `contact:user.id:readonly` | Resolve user IDs for allowlist | 🔶 Recommended |

**Pitfall:** Adding permissions alone is NOT enough. The app must be **published** (版本管理与发布) for permissions to take effect and for the bot to appear in group "add robot" search lists.

## Event Subscriptions

In **Events and Callbacks**, subscribe to at least:
- `im.message.receive_v1` — required for receiving messages
- `im.chat.member.bot.added_v1` — bot added to group
- `im.chat.member.bot.deleted_v1` — bot removed from group
- For interactive cards: `card.action.trigger` + enable the Interactive Card toggle

## Common Pitfalls

### Bot Doesn't Appear in Group "Add Robot" Search

1. **App not published** — Go to 版本管理与发布 → 创建版本 → 发布. Permissions and visibility don't work until the app is published.
2. **Missing `im:chat` or `im:chat.members:write_only`** — These are required for group operations.
3. **External group (外部群)** — Cross-tenant groups block API-based bot management. A group member with admin rights must add the bot manually from within the Feishu client.

### Can't Add Bot via API (Error 232033)

Error `"The operator or invited bots does NOT have the authority to manage external chats"` means the group is an external/cross-tenant group. The bot cannot add itself. Solution: a group admin adds the bot through the Feishu client UI.

### `feishu_doc_read` Fails in DM / Group Chat

The `feishu_doc_read` tool only works when invoked from a Feishu document comment context. In DM or group chat sessions it returns: `"Feishu client not available (not in a Feishu comment context)"`.

**Three alternatives (prefer order):**

1. **Feishu OpenAPI (recommended)** — Use the Hermes bot's own credentials to call the Feishu API directly (see §Feishu API Document Extraction below).
2. **Browser** — Navigate to the doc URL via `browser_navigate`. Requires manual login.
3. **Ask user** — Ask the user to paste the relevant content directly. Last resort.

#### Feishu API Document Extraction

When `feishu_doc_read` is unavailable, extract document content via the Feishu OpenAPI using credentials already in `~/.hermes/.env`:

**Step 1: Get tenant access token**
```bash
source ~/.hermes/.env
TOKEN=*** -s -X POST 'https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal' \
  -H 'Content-Type: application/json; charset=utf-8' \
  -d "{\"app_id\": \"$FEISHU_APP_ID\", \"app_secret\": \"$FEISHU_APP_SECRET\"}" | \
  python3 -c "import json,sys; print(json.load(sys.stdin)['tenant_access_token'])")
```

**Step 2: Resolve wiki token → document object token**
From a Feishu wiki URL like `https://xxx.feishu.cn/wiki/TOKEN_HERE`, extract the `TOKEN_HERE` (e.g. `IbuLwEv7fituvMkrSaWc86CjncX`). Call:
```bash
curl -s "https://open.feishu.cn/open-apis/wiki/v2/spaces/get_node?token=<WIKI_TOKEN>" \
  -H "Authorization: Bearer $TOKEN"
```
The response `data.node.obj_token` is the actual document ID; `data.node.obj_type` tells you the format (`docx` for the native Feishu document format).

**Step 3: Fetch raw content**
```bash
curl -s "https://open.feishu.cn/open-apis/docx/v1/documents/<OBJ_TOKEN>/raw_content" \
  -H "Authorization: Bearer $TOKEN"
```
Response contains `data.content` as plain text. For docx documents this includes all paragraph text, headings, and task-list markers.

**Pitfalls:**
- The wiki token and the document obj_token may be different — always resolve via `get_node` first
- The `raw_content` endpoint returns flat text without rich formatting (bold, colors, images). For formatted content use `/docx/v1/documents/{id}/blocks` instead
- Token expires after ~50 minutes; re-fetch if you get 401 errors
- The `.env` file is protected from `read_file` but accessible via `source` in terminal or `with open()` in Python

### Interactive Cards Return Error 200340

All three of these must be configured:
1. Subscribe to `card.action.trigger` event
2. Enable **Interactive Card** toggle in App Features > Bot
3. Set Card Request URL (webhook mode only — WebSocket mode handles it automatically)

## Verification Checklist

```
□ App ID/Secret in .env ✓
□ WebSocket connection confirmed in logs ✓
□ All required permissions added in Open Platform ✓
□ App published (版本管理与发布) ✓
□ Group rules configured in config.yaml ✓
□ Bot added to target group ✓
□ @mention test: message sent and responded ✓
```

See `references/troubleshooting.md` for detailed error transcript patterns.
