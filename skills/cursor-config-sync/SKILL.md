---
name: cursor-config-sync
description: "管理 cursor-config 与 Hermes skills 的同步。将 deosiree/cursor-config 仓库中的 skills 自动同步到 Hermes skill 库，每次 cursor-config 更新后自动扩充。"
version: 1.0.0
author: deii
tags:
  - sync
  - cursor
  - config
  - skills
  - automation
related_skills:
  - hermes-agent
  - cc-switch
---

# Cursor Config Sync

自动将 `deosiree/cursor-config` 仓库中的 skills 同步到 Hermes skill 库。**使用软连接（symlink）模式**——文件实际存储在 cc-switch 缓存中，Hermes 的 skills 目录只存放 symlink 指针。

## 为什么用 symlink

- **源仓库更新后自动生效** — symlink 指向最新文件，无需重新复制
- **零空间占用** — 不会在 Hermes skills 目录产生重复数据
- **cc-switch 维护一致性** — Hermes 始终看到的是 cc-switch 的当前版本
- **自定义 skill 不受影响** — 非 symlink 的目录被跳过，不会覆盖

## 触发方式

- **手动同步**: `bash ~/.hermes/scripts/sync-cursor-skills.sh`
- **定时同步**: cron job `Cursor Config Sync` 每 6 小时
- **查询状态**: 「查一下 cursor sync 状态」→ `hermes cron list | grep Cursor`

## 同步链路

```
GitHub deosiree/cursor-config
  → cc-switch 定期 git pull（15 个源仓库之一）
    → ~/.cc-switch/skills/ ← 最新文件物理存储于此
      → ~/.hermes/skills/  ← symlink 指向此处（自动更新）
```

## 已同步 Skills

来自 cursor-config 的 31 个 skill 已通过 symlink 集成到 Hermes：

| 分类源 | Skills |
|:--|:--|
| vue-skills/ | map-wire-stable, create-mock-module, 组件-操作列折叠, 表单校验-规则工厂formRules 等 |
| dev-skills/ | data-flow-check, dom-utils-check, prototype-driven-dev 等 |
| md-skills/ | post-mortem, gen-README, 文档转播客, conversation-summary 等 |
| debug-or-review-skills/ | codex-session-watchdog, file-check 等 |
| common-skills/ | QA转面经, route-api-gateway, cookie-session-tenant-isolation 等 |
| agent-skills/ | extract-shell, map-prompt2skill 等 |
| system-skills/ | gen-perms-apis, write-skill, write-skill-single 等 |
| 其他子目录 | api-gateway-add, api-gateway-deprecate, jsdoc-cn-uncommitted 等 |

## 工作机制

1. cron job 每 6 小时运行 `sync-cursor-skills.sh`
2. 脚本查询 cc-switch DB，获取 cursor-config 归属的全部 skill 目录名
3. 尝试 `git pull` cursor-config 仓库（SSH，20s 超时保护）
4. 仓库不可用则回退到 cc-switch 缓存（不报错，下次重试）
5. 对每个 skill 目录：
   - 优先从 `~/cursor-config/` 定位源目录
   - 回退至 `~/.cc-switch/skills/<dir>/`
   - **创建 symlink**: `ln -sfn <src> ~/.hermes/skills/<dir>`
   - 已有**真实目录**（非 symlink）的 skill 跳过不覆盖 → 保护自定义 skill

## 脚本文件

| 文件 | 用途 |
|------|------|
| `scripts/sync-cursor-skills.sh` | 主同步脚本（cron 调用入口） |
| `~/.hermes/scripts/sync-cursor-skills.sh` | 部署后的副本 |

## 维护命令

```bash
# 手动触发同步
bash ~/.hermes/scripts/sync-cursor-skills.sh

# 查看 cron 状态
hermes cron list | grep Cursor

# 清理失效 symlink（当源目录被删除时）
find ~/.hermes/skills/ -xtype l -delete

# 查看哪些是 symlink（哪些是自定义）
ls -la ~/.hermes/skills/ | grep '\->'
```
