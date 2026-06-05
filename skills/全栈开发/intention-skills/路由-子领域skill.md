---
name: 路由-子领域skill
description: 根据任务类型分析结果，路由到对应的 feature skill。由全栈开发 parent agent 调用。
---

# 路由-子领域 skill

## 职责

接收从 [[分析-开发任务类型]] 产出的分类结果，决定加载哪个 feature skill。

## 路由表

| 任务类型 | 目标 skill |
|----------|-----------|
| `agent应用开发` | [[../feature-skills/agent应用开发]] |
| `rag系统设计` | [[../feature-skills/rag系统设计]] |
| `前后端开发` | [[../feature-skills/前后端开发]] |
| `数据库与存储` | [[../feature-skills/数据库与存储]] |
| `测试与质量评估` | [[../feature-skills/测试与质量评估]] |
| `通用架构与DevOps` | [[../feature-skills/通用架构与DevOps]] |
| `other`（兜底） | [[../feature-skills/前后端开发]] |

## 多标签路由

当 `multilabel=true` 时，按以下主次顺序加载：

1. 主任务 skill（完整加载）
2. 次要任务 skill（通过 `[[双链]]` 部分引用，仅加载相关章节）

例如用户问「在 FastAPI 项目里集成 RAG 并对检索做评估」：
- 主：[[../feature-skills/rag系统设计]]（完整）
- 次：[[../feature-skills/前后端开发]]（API 集成部分）
- 次：[[../feature-skills/测试与质量评估]]（检索评估部分）

## 兜底策略

- 路由失败时，默认加载 [[../feature-skills/前后端开发]] — 因为该子 skill 覆盖最通用的开发场景
- 若 agent 无法确定分类，回退到父级 SKILL.md 的 6 条核心原则，直接执行不路由
