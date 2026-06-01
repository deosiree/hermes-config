# Feishu Bot Troubleshooting Reference

## Error Patterns from Real Sessions

### Error 232033: External Chat Access Denied

```
{"code":232033,"msg":"The operator or invited bots does NOT have the authority to manage external chats."}
```

**Root cause:** The target group is an 外部群 (external/cross-tenant group). The bot's tenant token cannot manage groups that span multiple organizations.

**Resolution:**
- A **group admin** (who is already a member) must add the bot through the Feishu client UI
- Go to group settings → 设置 → 群机器人 → 添加机器人
- If the bot doesn't appear in search, the app hasn't been published yet

### Error 99991672: Missing Scope

```
{"code":99991672,"msg":"Access denied. One of the following scopes is required: [im:chat, im:chat.members:write_only]."}
```

**Root cause:** The app hasn't been granted the required scopes.

**Resolution:**
1. Go to https://open.feishu.cn/app/ → your app → 权限管理
2. Add `im:chat` and `im:chat.members:write_only`
3. The error response includes a direct authorization link: `https://open.feishu.cn/app/<app_id>/auth?q=im:chat,im:chat.members:write_only&op_from=openapi&token_type=tenant`
4. **Key step:** Permissions don't take effect until the app is **published** (版本管理与发布 → 创建版本 → 发布)

### `feishu_doc_read` Not Available

```
{"error": "Feishu client not available (not in a Feishu comment context)"}
```

**Root cause:** The `feishu_doc_read` tool is gated to Feishu document comment/reply sessions. It is NOT available in DM or group chat sessions with the bot.

**Workarounds:**
- Ask the user to paste or screenshot the document content
- Use the browser tool if the document is publicly accessible (but Feishu requires login)
- The document can only be read natively when the agent is invoked from an @mention on a Feishu document comment

### "Add Robot" List Is Empty

**Common checklist:**
1. Has the app been **published**? Check 版本管理与发布. Unpublished apps don't appear in group bot search.
2. Are all required permissions added? (see SKILL.md)
3. Is the group an external group? If so, only manual addition by a group admin works.
4. Is the bot's app set to "所有人可搜索"? Check in 应用设置 → 应用可用性.

## Feishu Bot Identity

Bot info can be queried via API:

```bash
# Get tenant token
curl -X POST https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal \
  -H 'Content-Type: application/json' \
  -d '{"app_id":"cli_xxx","app_secret":"secret..."}'

# Get bot info
curl https://open.feishu.cn/open-apis/bot/v3/info \
  -H 'Authorization: Bearer <token>'
```

Response shape:
```json
{
  "bot": {
    "activate_status": 2,
    "app_name": "爱马仕",
    "open_id": "ou_xxx",
    "avatar_url": "..."
  }
}
```

`activate_status: 2` means the bot is activated. This alone doesn't mean it's published to the app directory.

## Group Chat ID Discovery

The user's DM chat ID is visible in gateway logs:
```
[Feishu] Inbound dm message received: ... chat_id=oc_71cc0110b81f16f84d4ad31e47d5c123
```

Use this ID to configure `FEISHU_HOME_CHANNEL` or `group_rules` in config.yaml.
