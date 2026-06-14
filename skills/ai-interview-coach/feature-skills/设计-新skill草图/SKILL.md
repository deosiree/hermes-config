---
name: 设计-新skill草图
description: 基于诊断结果，设计新 skill 的 name/description/workflow 草图，供用户确认。
---

# 核心任务

根据 `诊断-自我能力评估` 输出的缺口清单，为每个待新增的 skill 设计草图。

## 何时触发

- `诊断-自我能力评估` 输出触发迭代后

## 输入

| 参数 | 说明 |
|------|------|
| 缺口列表 | 诊断阶段输出的缺口清单 `[{type, description}]` |
| 类型 | intention-skill / feature-skill |

## 流程

### Step 1：确定技能类型

```
对每个缺口：
  ├── intention-skill → 负责"判断/路由/编排"类任务
  └── feature-skill → 负责"执行/写入/计算"类任务
```

### Step 2：设计草图

```
生成以下要素：
  name: {skill-name}（中文，如"复习-范围筛选"）
  description: 做什么 + 何时用 + 触发词
  workflow: 核心流程步骤（3-5步）

  参考格式：
  ---
  name: {技能名}
  description: {一句话说明}
  ---

  # 核心任务
  {任务概述}

  ## 流程
  Step 1: ...
  Step 2: ...
  Step 3: ...
```

### Step 3：展示给用户

```
输出草稿给用户确认：

## 📋 新 skill 设计草案

### 缺口：{缺口描述}

**类型**：{intention/feature}
**名称**：{技能名}
**描述**：{description}
**流程**：
1. {step1}
2. {step2}
3. {step3}

是否创建？ (Y/N)
```

### Step 4：执行或跳过

```
Y → 创建 SKILL.md 到对应目录
  ├─ intention-skill → intention-skills/{name}/SKILL.md
  └─ feature-skill → feature-skills/{name}/SKILL.md

N → 跳过，记录到缺口历史
```

## 输出

```json
{
  "created": ["intention-skills/复习-范围筛选/SKILL.md"],
  "skipped": [],
  "status": "created | skipped"
}
```

## 关键约束

- 不改变原 skill 的核心功能和用途
- 新 skill 必须通过用户确认才创建
- 创建后自动编排到主 skill 的路由表中
