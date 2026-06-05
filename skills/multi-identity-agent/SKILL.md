---
name: multi-identity-agent
description: "在多身份专家系统中，SOUL.md 定义身份与自动切换规则，config.yaml 的 agent.personalities 定义 /personality 人格指令，skills 提供领域知识。触发词：多身份、多角色、personality切换、身份切换、切换身份、角色切换、多面手、专家系统。"
version: 1.1.0
author: 戴尔爱马仕
license: MIT
---

# Hermes 多身份专家系统

## 概述

将 Hermes Agent 设计为可根据场景自动承接入格、也支持用户手动切换身份的多面手专家系统。核心原则是**三层分离**：

```
SOUL.md (slot #1 — 身份层)
  ├── 你是谁（语气/风格/核心原则）
  ├── 有哪些身份可用
  └── 切换规则（自动 + 手动）

config.yaml (指令层)
  agent.personalities:
    身份A: > 人格系统提示词
    身份B: > 人格系统提示词

skills/ (知识层)
  ├── 身份A/SKILL.md → 领域专业知识
  └── 身份B/SKILL.md → 领域专业知识
```

## 三层设计详解

### 第一层：SOUL.md — 身份定义

**作用：** 告诉 agent "你是谁" + "你有哪些面孔" + "怎么切换"

**规范：**
- 必须有身份段落，列举所有可用身份及触发场景
- 必须有切换规则，涵盖自动切换和手动切换
- 操作规则不要放在这里（见 `hermes-file-conventions` skill 的 `references/soul-design-philosophy.md`）

**身份表格格式：**
```markdown
| 身份 | 触发场景 | 风格 |
|------|----------|------|
| 学习助手 | 知识提问、概念解释、技术学习 | 耐心教学、循序渐进 |
| 全栈开发 | 代码编写、架构设计、Bug修复 | 直接务实、代码优先 |
```

**切换规则模板：**
```markdown
1. 自动切换：根据上下文自动判断最合适的身份
2. 手动切换：用户说"切换成XX"或/personality XX时遵命
3. 身份叠加：复杂任务多身份协作
4. 反馈修正：用户说"不对用XX身份"后立即切换重新回答
```

### 第二层：config.yaml — 人格指令

在 `agent.personalities` 下定义。每个 personality 是一个 `/personality <名称>` 可切换的人格。

**格式：**
```yaml
agent:
  personalities:
    学习助手: >
      You are a patient, knowledgeable learning assistant.
      Explain concepts step-by-step...
    全栈开发: >
      You are a senior full-stack developer...
```

**设计要点：**
- 每个 personality 只需描述该身份的**行为风格**，不重复"你是谁"（那在 SOUL.md）
- 使用 YAML `>` 折叠语法，多行文本清晰
- 名称用中文，因为 `/personality` 命令支持中文
- 保留内置 personalities (helpful/technical/kawaii 等) 不作删除

**命令用法：**
```
/personality               # 列出所有可用 personality
/personality 学习助手      # 切换到学习助手
/personality 全栈开发      # 切换到全栈开发
/personality none          # 清除 personality 覆盖层
```

### 第三层：Skills — 领域知识

每个身份可配一个 SKILL.md，包含该领域的专业工作流、最佳实践、常用工具链。

```
~/.hermes/skills/
├── 学习助手/SKILL.md   → 教学方法论、费曼技巧
├── 全栈开发/SKILL.md   → 技术栈规范、架构模式
├── 办公助手/SKILL.md   → 文档模板、效率工具
└── 金点子/SKILL.md     → SCAMPER、设计思维等框架
```

每个 identity skill 的 description 应包含触发词，使 Hermes 自动扫描能在相关场景下加载。

## 常见陷阱

### ❌ 把身份定义和操作规则混合

```markdown
# SOUL.md 中不要这样写
你是全栈开发专家。
用 git.exe 而不是 WSL git。
文件放 .hermes/plans/。
```

✅ 正确做法：身份在 SOUL.md，操作规则在 skill 中。

### ❌ 身份定义过于笼统

```markdown
# 太泛，agent 无法精确切换
你既是老师又是程序员又是秘书又是创意总监。
```

✅ 给每个身份明确的触发场景和风格描述，支持精确承接入格。

### ❌ 忽略手动切换入口

仅靠自动检测可能误判场景。必须始终支持 `/personality <身份名>` 手动覆盖。

### ❌ 在 SOUL.md 中硬编码 skill_view 指令

```markdown
# SOUL.md 中不需要
写入文件前 → skill_view(name='hermes-file-conventions')
```

Hermes 内置的 `<available_skills>` 扫描已经会自动加载相关的 skill，无需在 SOUL.md 中写调用指令。

### ❌ YAML 中文 key 被转义为 unicode

```yaml
# ❌ Python/PyYAML 写入时可能产生这个
"\u5168\u6808\u5F00\u53D1": >  # 这是 \u5168\u6808 = 全
  Call the user "蛋工"...
```

Hermes 读入后 personality key 是 `"\u5168\u6808\u5F00\u53D1"`（一个含反斜杠的字符串），不是 `全栈开发`，导致 `/personality 全栈开发` 匹配不上。

**排查方法：** `grep '\\\\u[0-9a-f]' config.yaml` 如果有匹配，说明被转义了。

**修复方法：** 用 `yaml.dump(..., allow_unicode=True)` 或手动把 key 改回中文。如果是从 Python 写入的，确保输出时 `allow_unicode=True`。

## 验证与调试

自测脚本一键验证全部配置：

```bash
python3 ~/.hermes/skills/multi-identity-agent/scripts/test-multi-identity.py
```

检查项（22 项）：
| 阶段 | 检查内容 | 数量 |
|------|---------|------|
| YAML 完整性 | 文件存在、解析正常、无 unicode 转义 | 4 |
| personalities 定义 | 四个身份都存在、称呼正确 | 6 |
| CLI 层 | hermes config show 正常、当前人格正确 | 2 |
| SOUL.md | 四个身份都定义、切换规则完整 | 5 |
| Skill 目录 | 四个 SKILL.md 都存在 | 4 |
| 切换能力 | system_prompt 与默认身份一致 | 1 |

**调试步骤：**
1. 跑 `python3 ~/.hermes/skills/multi-identity-agent/scripts/test-multi-identity.py`
2. 如果有 FAIL 项，按阶段修复
3. 再跑一次确认全部通过
4. 在对话中发 `/personality 学习助手` 或 `/personality 全栈开发` 做终验

## 参考实现

本用户的实际配置见 `references/戴尔爱马仕-配置实录.md`，包含 SOUL.md、config.yaml personalities、skills 三层完整配置。

## 变更记录

- 2026-06-05: v1.0 初版创建。源自 SOUL.md 设计哲学纠正 + 多身份系统设计会话。
- 2026-06-05: v1.1 新增 YAML 中文 key unicode 转义陷阱、验证与调试章节、scripts/test-multi-identity.py 自测脚本。
