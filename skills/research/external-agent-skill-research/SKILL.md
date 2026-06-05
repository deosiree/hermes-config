---
title: 外部 Agent Skills 调研与集成
name: external-agent-skill-research
description: 当用户让你了解/分析/安装外部 AI Agent 技能、插件、工具集合，或问"有什么值得装的 skills"时使用。系统化调研高星开源项目，评估 Hermes 兼容性，选择最优集成路径。
category: research
---

# 外部 Agent Skills 调研与集成

## 触发条件

当用户：
- 分享一篇介绍第三方 AI Agent 工具/技能的文章或链接
- 问"有什么值得 Hermes 装的 skills"
- 说"看看这个项目的 skills"
- 想了解某个工具/插件能否用于 Hermes
- 说"找找其他高星项目有没有值得学习的"

## 核心原则

1. **先查现有，再想新增** — 优先检查 cc-switch DB 是否已有对应 repo/skills。用户已有 15 个源仓库、282 个 skills，很多高星项目其实已配置但未启用。先全部启用再评估缺口。
2. **读原文，不造轮子** — 先读项目的 GitHub README 和官方文档，不要猜测或自己从头写 skill。上游很可能已有 Hermes 适配说明。
3. **看高星，不偏信 — 调研多个项目**，比较社区认可度（stars、forks、活跃度），不只看一个来源。
4. **优先集成，少重构** — 优先用项目自带的安装脚本/适配层，而不是读完后自己重写一遍。
5. **抽概念，不绑定** — 当第三方插件是特化平台（如 Claude Code plugin）不能直接装时，提取其**工作流设计理念**和**结构模式**，评估能否作为 Hermes skill 落地。

## 步骤

### 0. 前置检查：cc-switch 已有设施审计（必做）

在调研任何外部项目之前，先审计当前 cc-switch 的覆盖情况：

```bash
# 检查已配置的源仓库
python3 -c "
import sqlite3
conn = sqlite3.connect('$HOME/.cc-switch/cc-switch.db')
cur = conn.cursor()

# 每个仓库的技能数量
cur.execute('''
    SELECT r.owner||'/'||r.name as repo,
           COUNT(s.id) as total,
           SUM(CASE WHEN s.enabled_hermes=1 THEN 1 ELSE 0 END) as hermes_on
    FROM skill_repos r
    LEFT JOIN skills s ON s.repo_owner=r.owner AND s.repo_name=r.name
    GROUP BY r.owner, r.name
    ORDER BY total DESC
''')
for row in cur.fetchall():
    print(f'{row[0]:50s} total={row[1]:3d}  hermes_on={row[2]:3d}')
"
```

注意：有些高星仓库（如 `ComposioHQ/awesome-claude-skills` 63k⭐）虽然是 awesome-list，配置在 cc-switch 中但**实际产生 0 个 skills**（只有 README 链接，没有 SKILL.md 文件）。不要被高 star 数误导。

### 1. 快速了解文章/介绍

如果入口是微信公众号文章或博客：
- 用 `wechat-article-retrieval` skill 绕过反爬提取正文
- 概览文章介绍的工具有哪些、亮点是什么

### 2. 定位 GitHub 仓库

- 文章提到的项目名 → 搜索 GitHub
- 注意看：stars、最近更新、README 质量

### 3. 阅读 GitHub README

直接访问 `github.com/{owner}/{repo}`，重点看：

```yaml
兼容性: 是否支持 Hermes / Claude Code / Codex / Cursor / 通用 SKILL.md
安装方式: 有无一键安装脚本、symlink 同步方式
Skills 数量: 哪些类别、质量如何
维护状态: 最近 commit、issues 活跃度
许可证: MIT/Apache 等
```

### 4. 检查 Hermes 兼容性

兼容性有三个层级：

| 层级 | 特征 | 行动 |
|------|------|------|
| **直接兼容** | 项目有 `.hermes/skills/` 目录或 `sync-hermes-skills.py` 脚本 | 运行安装脚本即可 |
| **可适配** | 项目用通用 `SKILL.md` 格式 + `~/.claude/skills/` 目录 | 用 symlink 或 copy 同步到 `~/.hermes/skills/` |
| **概念可学** | 插件是专有平台格式（如 Claude Code plugins） | 提取工作流/模式/设计理念，评估是否值得落地为 Hermes skill |

### 5. 深度阅读关键技能的 README

- 挑 3-5 个最值得的 skill，读它们的 SKILL.md 或 README
- 重点关注：功能描述、使用场景、工作流步骤、依赖项
- 如果项目有 `SKILL-AUTHORING-STANDARD.md` 或公约文档，一并阅读

### 6. 给出推荐

按优先级排序推荐：

```
🔥 最推荐（直接装/立即可用）
[skill A] — 原因
[skill B] — 原因

✅ 值得参考（提取理念）
[skill C 的某工作流] — 可落地为 Hermes skill

❌ 不适用
[skill D] — 原因（平台绑定/太专用/质量低）
```

## 已知高星项目索引

| 项目 | Stars | Hermes 兼容 | 概况 |
|------|-------|------------|------|
| [alirezarezvani/claude-skills](https://github.com/alirezarezvani/claude-skills) | 17.1k | ✅ 直接兼容（`.hermes/skills/` + sync 脚本） | 338 skills, 16 领域, 51 agents, 87 命令 |
| [VoltAgent/awesome-agent-skills](https://github.com/VoltAgent/awesome-agent-skills) | 24k | ✅ 通用 SKILL.md 格式 | 1424+ skills，官方团队出品（Anthropic/Google/Vercel/Stripe/Cloudflare） |
| [anmthropics/claude-plugins-official](https://github.com/anthropics/claude-plugins-official) | 29k | ❌ Claude Code 插件格式 | 官方插件市场，feature-dev 等工作流值得学 |
| [ComposioHQ/awesome-claude-skills](https://github.com/ComposioHQ/awesome-claude-skills) | 63k | ❌ 目录索引（非实际 skills） | awesome list，指向其他项目。已在 cc-switch 中但产出 0 skills |

### 查看当前是否已在 cc-switch 中

部分高星项目可能**已经配置在 cc-switch 的源仓库列表**中但未启用 Hermes（如 `anthropics/skills`、`vercel-labs/skills`、`ComposioHQ/awesome-claude-skills`）。要先：

1. 查 DB 确认是否已有对应 repo
2. 如有 → 在 cc-switch 中启用 Hermes
3. 运行 `cc-switch skills sync --app hermes` 同步到本地
4. 如仍为 0 条 → 检查是否为 awesome-list（纯目录链接而非实际 SKILL.md 文件）

## 已知陷阱

- **raw.githubusercontent.com 经常超时** — 改用 GitHub API + browser_console 或 GitHub Web UI 读 README
- **微信公众号链接有反爬** — 用 `wechat-article-retrieval` skill 的 curl + MicroMessenger UA 方法
- **不要急着自己写 skill** — 上游可能有现成的安装方式，先确认再动手
- **高 star 不等于高质量** — 检查实际 SKILL.md 内容，有些项目是批量生成的

## 参考

- `wechat-article-retrieval` skill — 微信公众号文章提取
- `write-skill` → `写skill-lite` — 如果最终决定落地为 Hermes skill
