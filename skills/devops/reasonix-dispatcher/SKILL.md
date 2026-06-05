---
name: reasonix-dispatcher
description: 智能任务分发引擎。编码/问答/分析类任务自动路由到 Reasonix 执行（利用 DeepSeek prefix cache），Gateway 类任务留在 Hermes。触发词：用 Reasonix、委派 Reasonix、分发任务、dispatch、自动路由、省 token、缓存优化、推理优先、跑代码、分析代码、debug、重构、写脚本。
---

# Reasonix Dispatcher — 智能路由引擎

当收到编码/问答/分析类请求时，自动通过 `reasonix-dispatcher.py` 路由到 Reasonix 执行，利用其 Immutable Prefix + Append-Only Log 实现 >90% 前缀缓存命中。Hermes 只做轻量编排。

## 核心理念

```
用户提问
  → dispatcher intent detection（零 LLM 规则引擎）
    → 'code'|'qa'|'analysis'  → reasonix run（重推理在 Reasonix 里）
    → 'orchestration'          → Hermes 主模型（轻量回复）
```

## 前置条件

- Reasonix 已安装: `reasonix --version`
- 环境变量: `DEEPSEEK_API_KEY`（通过 Hermes .env 继承）

## 操作

### 1. 使用 Dispatcher（推荐方式）

```python
# 引入
from scripts.reasonix_dispatcher import dispatch, classify, is_available

# 检测意图
intent = classify("帮我写个 Python 脚本")
# → "code"

# 分发任务（带 skill 桥接）
result = dispatch(
    query="帮我写个 Python 脚本读取 CSV",
    loaded_skills=["write-skill"],  # 可选：传入已加载的 Hermes skill
    workdir="/root/.hermes"
)
# → result = {"route": "reasonix", "intent": "code", "skill_used": "write-skill", ...}

# 检查 Reasonix 是否可用
if is_available():
    # 走 reasonix
    pass
else:
    # 静默回退 Hermes
    pass
```

### 2. CLI 模式

```bash
# 基础分发
python3 ~/.hermes/skills/devops/reasonix-dispatcher/scripts/reasonix-dispatcher.py \
  "帮我写个脚本" --workdir /root/.hermes

# 带 skill 桥接
python3 ~/.hermes/skills/devops/reasonix-dispatcher/scripts/reasonix-dispatcher.py \
  "分析这个架构" --skill darwin-skill --workdir /mnt/c/.../repo
```

### 3. Skill Bridge（Hermes skill → Reasonix playbook）

当 Hermes 加载了一个 skill 且命中 Reasonix 意图时，把 skill 内容同步到 Reasonix 的 `.skills/` 目录，使 Reasonix 的 `/skill <name>` 命令也能加载它：

```bash
# 桥接到项目目录
bash ~/.hermes/skills/devops/reasonix-dispatcher/scripts/skill-bridge.sh \
  reasonix-dispatcher /mnt/c/.../repo

# 然后在 Reasonix 中：
# /skill reasonix-dispatcher && 帮我写个脚本
```

## Agent 自动执行规则

当收到用户消息时，按以下顺序决策：

```
1. classify(query)
   → 'orchestration' → 跳过 Reasonix，走 Hermes 主模型
   → 'code' | 'qa' | 'analysis':
     2. 检查 is_available()
        → False → 回退 Hermes
        → True:
          3. 检查当前是否已加载任何 skill
             → 有 → skill-bridge 同步 + dispatch(query, loaded_skills=...)
             → 无 → dispatch(query, loaded_skills=None)
          4. 检查 result["route"]:
             → 'reasonix' → 用 result["reasonix_output"] 回复用户
             → 'hermes_fallback' → 走 Hermes 主模型兜底
```

## 失败处理

| 触发条件 | 一线修复 | 仍失败兜底 |
|----------|----------|------------|
| reasonix 未安装 | `is_available()` 返回 False | 静默回退 Hermes，不报错 |
| reasonix run 超时（>180s） | 中断执行，返回 `route: hermes_fallback` | 走 Hermes 主模型处理 |
| reasonix run 非零退出 | `[WARN]` 输出到 stderr | `route: hermes_fallback` |
| skill SKILL.md 找不到 | 跳过 skill 桥接（仍走纯 Reasonix） | 不影响主流程 |
| dispatcher 内部异常 | catch-all，不崩溃 | `route: hermes` + error 字段 |

## 不做什么

| 反模式 | 为什么不做 |
|--------|-----------|
| 用 LLM 做 intent detection | 本为了省 token，先花一笔判断 |
| dispatch 飞书/Gateway 任务 | Gateway 不需要 DeepSeek cache |
| 不设 timeout | reasonix run 可能卡死 |
| 忽略 Reasonix 原生 skill 机制 | `/skill <name>` 是 Reasonix 原生能力，应该用 |
| 多个任务塞进同一 reasonix run | 混在一起 → cache 失效 |
| 修改 Hermes system prompt 动态内容 | 破坏 DeepSeek 字节级 prefix cache |

## 关联文件

| 文件 | 用途 |
|------|------|
| `[[scripts/reasonix-dispatcher.py]]` | 核心分发引擎 |
| `[[scripts/skill-bridge.sh]]` | SKILL.md → Reasonix .skills/ 桥接 |
| `[[assets/frontmatter-template.yaml]]` | frontmatter 模板 |
| `[[templates/before]]` | 改前：Hermes 全程跑 |
| `[[templates/after]]` | 改后：Reasonix 委派 |

## 使用示例

```text
用户：帮我用 Python 写个脚本分析 CSV
Agent：
  1. classify → "code"
  2. is_available → True
  3. dispatch(query="帮我用 Python 写个脚本分析 CSV")
  4. result["route"] = "reasonix"
  5. 把 result["reasonix_output"] 整理后回复用户
  （推理在 Reasonix 里完成，Hermes 只编排和转发）
```
