---
name: sync-plans-to-obsidian
description: 将 Hermes 沉淀的文档（Plans / Skills / 分析文档）自动同步到 Obsidian Wiki，形成双向链接的知识库。覆盖：同步脚本运行、索引维护、双链引用转换、Wiki 目录结构搭建。触发词：沉淀到Obsidian、同步知识、Wiki、双链引用、知识落盘、plans 同步、Obsidian 笔记。不要触发：用户询问代码实现、Bug 修复、API 设计。
tags: [doc-sync, obsidian, wiki, knowledge-base]
---

# Hermes → Obsidian 文档同步

将 Hermes 沉淀的文档自动同步到 Obsidian Wiki，形成双向链接的知识库。

## 何时触发

| 用户说 | 触发？ | 理由 |
|--------|--------|------|
| "沉淀到 Obsidian" | ✅ | 明确意图 |
| "同步知识到 Wiki" | ✅ | 明确意图 |
| "翻翻 Open WebUI 的 Plan" | ✅ | Plan 已同步到 Wiki，需加载 |
| "双链引用怎么搞" | ✅ | 需要文档同步 |
| "知识落盘" | ✅ | 同上 |
| "帮我修这个 bug" | ❌ | 编码任务，走全栈开发 |
| "这个 API 怎么设计" | ❌ | 架构设计，不触发 |
| "帮我跑测试" | ❌ | 终端执行，不触发 |

## 前置条件

1. **确认 Obsidian Wiki 路径** — 默认：`/mnt/c/Documents/Repertory/Hermes-Obsidian`
2. **目录结构已存在** — `Hermes Wiki/Plans/` 和 `Hermes Wiki/INDEX.md`（首次使用需创建）

## 同步流程

### Step 1: 运行同步脚本

```bash
# 同步所有 Plans
python3 /root/.hermes/scripts/sync-plans-to-obsidian.py

# 同步单个文件
python3 /root/.hermes/scripts/sync-plans-to-obsidian.py 2026-06-05_open-webui-modding-plan.md

# 只更新索引
python3 /root/.hermes/scripts/sync-plans-to-obsidian.py --update-index
```

### Step 2: 验证同步结果

```bash
find /mnt/c/Documents/Repertory/Hermes-Obsidian -name "*.md" | wc -l
# → 应有 ≥2 个文件（INDEX.md + Plans/）
```

### Step 3: 在主 Plan 中加双链引用

```markdown
> 📎 详细源码剖析：[[2026-06-06 Open WebUI 源码深度分析]]
```

同步脚本自动转换格式：`[[文件名|显示文本]]` → `[[Obsidian 友好名]]`

## 🔴 CHECKPOINT · 执行前确认

| 操作 | 检查项 | 不满足时 |
|------|--------|----------|
| 首次同步 | 目标目录是否存在？ | 不存在则 `mkdir -p` 创建 |
| 文件覆盖 | 目标文件已存在？ | 不覆盖，追加时间戳后缀 |
| 脚本执行 | Python3 可用？ | `python3 --version` 检查，无则 `apt install python3` |

## 失败模式

| 触发条件 | 一线修复 | 仍失败兜底 |
|----------|----------|------------|
| Wiki 目录不存在 | `mkdir -p /mnt/c/Documents/Repertory/Hermes-Obsidian/Plans` | 仍失败 → 检查磁盘空间 `df -h` |
| 同步脚本不存在 | 告知用户：需先创建脚本 | 用户拒绝 → 手动复制文件 |
| Python3 未安装 | `apt-get update && apt-get install -y python3` | 仍失败 → 用 bash 脚本替代 |
| 双链引用格式不匹配 | 兼容 `[[file]]` 和 `[[file|text]]` | 仍失败 → 人工检查文件名 |

## 目录约定

```
/root/.hermes/plans/          # Hermes 内部 Plan 源
├── INDEX.md                  # Hermes 内部索引
├── 2026-06-06_xxx.md         # Plan 文件（日期前缀）
└── scripts/sync-plans-to-obsidian.py  # 同步脚本

/mnt/c/Documents/Repertory/Hermes-Obsidian/  # Obsidian Wiki 侧
├── INDEX.md                  # Obsidian 侧索引（自动更新）
└── Plans/                    # 同步后的 Plan
    ├── 2026-06-05-xxx.md
    └── 2026-06-06-xxx.md
```

## 反例黑名单

以下场景 **绝不加载本 skill**：
- ❌ 用户请求代码实现、Bug 修复 → 全栈开发
- ❌ 用户询问 API 设计、接口定义 → 全栈开发
- ❌ 用户说"帮我跑测试" → 终端执行，不触发
- ❌ 用户说"清空桌面" → 不是本 skill 职责范围

以下操作 **绝不自动执行**：
- ❌ 覆盖已存在的 Obsidian Wiki 文件（无时间戳后缀）
- ❌ 删除 Obsidian Vault 中的任何文件
- ❌ 修改 Obsidian 配置文件（.obsidian/*.json）
