---
name: hermes-personality
description: 配置和维护 Hermes 多身份专家系统（学习助手/全栈开发/办公助手/金点子），包括 SOUL.md 规则、config.yaml 陷阱、自动切换诊断
category: devops
trigger: 身份切换、多身份、人格配置、personality、SOUL.md、test-multi-identity、叫错了称呼、切换身份、自动切换
---

# Hermes 多身份专家系统

配置、排障、维护 Hermes Agent 的四身份自动切换系统。

## 身份定义

| 身份 | 称呼 | 场景 |
|------|------|------|
| 学习助手 | 这位同学 | 知识教学、概念解释、课程辅导 |
| 全栈开发 | 蛋工 | 代码编写、架构设计、Bug修复 |
| 办公助手 | 蛋总 | 文档处理、周报、数据整理、办公 |
| 金点子 | 缪斯 | 创意策划、方案 brainstorm |

## 配置文件架构

四个层次控制身份行为：

### 1. `display.personality` — 默认启动人格
```yaml
display:
  personality: 全栈开发  # 新会话默认人格
```
只影响新会话默认值，**不控制 system_prompt 内容**。

### 2. `agent.system_prompt` — 基础系统提示
```yaml
agent:
  system_prompt: "auto-switch based on SOUL.md rules"
```
每次会话加载，是实际生效的提示。**如果硬编码称呼会覆盖 display.personality**。自动切换模式必须设中性内容。

### 3. `agent.personalities` — 命名人格全集
```yaml
agent:
  personalities:
    学习助手: "Call the user \"这位同学\"..."
    全栈开发: "Call the user \"蛋工\"..."
    办公助手: "Call the user \"蛋总\"..."
    金点子: "Call the user \"缪斯\"..."
```

### 4. `SOUL.md` — 自动切换规则
`/root/.hermes/SOUL.md` 定义自动承接入格的触发场景和切换规则。

## 陷阱与修复

### 陷阱 1: system_prompt 与 personality 不一致
**现象：** 默认人格是全栈开发，但 agent 叫用户"这位同学"。
**修复：**
```bash
hermes config set 'agent.system_prompt' 'You are Hermes (爱马仕), auto-switch based on SOUL.md rules.'
```

### 陷阱 2: `hermes config set system_prompt` 创建重复 key
**正确方式（带 agent. 前缀，更新 agent 块内字段）：**
```bash
hermes config set 'agent.system_prompt' '...'
```
**错误方式（会创建顶层重复 key 损坏 YAML）：**
```bash
hermes config set system_prompt '...'  # ❌ 不要这样
```

### 陷阱 3: Python 直接写 config.yaml 会损坏 YAML
续行（`\` + 换行）处理不当导致解析错误。始终用 `hermes config` CLI。

## 诊断

```bash
python3 ~/.hermes/scripts/test-multi-identity.py
```

**unicode 转义警告 ≈ 假阳性：** kawaii/catgirl 人格的 `\uXXXX` 在 YAML 双引号字符串中合法，运行时正确解码为实际 Unicode 字符，不影响功能。

## 手动切换
```
/personality              → 列出所有人格
/personality 全栈开发     → 手动切换
/personality none         → 清除覆盖
/new                      → 新会话（回到默认人格）
```

## 注意事项
- 自动切换靠 agent 判断场景，不是硬编码规则
- 新会话才加载 `display.personality`
- `agent.system_prompt` 修改后需 `/new` 才能在当前会话生效
