---
name: hermes-file-conventions
description: 文件落盘规范：项目仓库/文档/计划的存放路径与命名规则。当用户询问文件放哪、路径规范、项目目录、git clone 方式、pnpm 依赖管理或跨文件系统搬迁时，先加载本 skill 确认路径合规。触发词：文件放哪、路径规范、项目目录、git clone、归档、落盘、Repertory。
---

# Hermes 文件放置规范

## Agent 架构

本 skill 已重构为 **agent 套件**，由以下子 skill 组成：

### 意图层（先判断做什么）

- `[[intention-skills/分析-文件现状]]` — 分析当前文件结构，判断是否需要迁移或整理
- `[[intention-skills/路由-文件操作]]` — 根据用户意图路由到正确功能子 skill

### 功能层（具体操作）

- `[[feature-skills/文件路径规范]]` — 各类文件存放规则、命名约定、路径判定流程
- `[[feature-skills/git操作]]` — 使用 git.exe 操作 Repertory 下的仓库；SSH 密钥设置见 [[references/ssh-git-auth]]
- `[[feature-skills/pnpm依赖管理]]` — pnpm workspaces 配置与迁移
- `[[feature-skills/跨文件系统搬迁]]` — WSL ↔ Windows 目录迁移流程
- `[[feature-skills/设计哲学]]` — SOUL.md vs Skills 职责划分与触发机制

## 快速路径

| 用户意图 | 加载路径 |
|----------|----------|
| "文件放哪" / "路径规范" / "新建项目" / "存放位置" / "归档" | → 分析-文件现状 → 文件路径规范 |
| "git clone" / "git操作" / "克隆" / "push" / "提交代码" | → 路由-文件操作 → git操作 |
| "pnpm" / "安装依赖" / "workspace" / "monorepo" / "node_modules" | → 路由-文件操作 → pnpm依赖管理 |
| "搬迁" / "搬家" / "迁移" / "/mnt/c/" / "9P" / "NTFS" | → 路由-文件操作 → 跨文件系统搬迁 |
| "规范类skill" / "SOUL" / "Soul规则" / "触发机制" / "加载skill" / "agent规则" | → 分析-文件现状 → 设计哲学 |

> 🔴 **CHECKPOINT** · 加载本 skill 后，若用户意图涉及：
> - 创建/移动/删除文件或目录 → 先确认路径合规再执行
> - git 破坏性操作（reset/force-push/checkout） → 先让用户确认
> - 跨文件系统搬迁 → 先检查 Git 工作树是否干净
>
> 未经用户确认的破坏性操作，严格禁止自动执行。
