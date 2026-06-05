# hermes-file-conventions — README

## 定位

本 skill 管理 Hermes 工作环境中的文件放置规范、Git 操作约定、依赖管理标准。已从单文件升级为 agent 套件。

## frontmatter 模式

本次采用 **本地中文模式**：
- `name`：`hermes-file-conventions`（保持英文 slug 向后兼容）
- `description`：中文触发描述

## 结构职责

| 目录 | 用途 |
|------|------|
| `SKILL.md` | agent 入口，路由表 |
| `intention-skills/` | 意图层子 skill：分析现状、路由决策 |
| `feature-skills/` | 功能层子 skill：具体操作规则 |
| `assets/` | agent 素材（few-shot 示例等） |

## 使用示例

```text
文件放哪？我要克隆 requirements-pool
→ hermes-file-conventions → git操作：用 git.exe 克隆到 C:\Documents\Repertory\personal\
```

```text
规范类skill该怎么理解
→ hermes-file-conventions → 设计哲学：SOUL.md 只放身份，操作规则放 skill
```

## 维护说明

- 新增文件类型映射 → `feature-skills/文件路径规范.md`
- 新增 Git 工具链 → `feature-skills/git操作.md`
- 新增包管理器 → `feature-skills/pnpm依赖管理.md`
- 新增迁移场景 → `feature-skills/跨文件系统搬迁.md`
