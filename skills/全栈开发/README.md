# 全栈开发 Agent 套件

全栈软件 + AI Agent 应用开发的端到端专家能力套件。

## 结构

```
全栈开发/
├── SKILL.md                   # 父级 agent（身份 + 路由，~50行）
├── intention-skills/
│   ├── 分析-开发任务类型.md     # 意图分析
│   └── 路由-子领域skill.md      # 路由决策
├── feature-skills/
│   ├── agent应用开发.md        # Agent 模式、LangGraph、MCP、Tool Use
│   ├── rag系统设计.md          # RAG 全链路
│   ├── 测试与质量评估.md        # 评估体系
│   ├── 前后端开发.md           # 传统全栈
│   ├── 数据库与存储.md          # 数据库/向量库
│   └── 通用架构与DevOps.md      # 架构/运维
├── assets/
├── references/
├── template/
└── evals/
```

## 快速入口

| 任务 | 入口 |
|------|------|
| 我要写一个 Agent | 加载 parent → 路由到 agent应用开发 |
| 我要做一个 RAG 知识库 | 加载 parent → 路由到 rag系统设计 |
| 帮我测试/评估 | 加载 parent → 路由到 测试与质量评估 |
| 写个前端/后端功能 | 加载 parent → 路由到 前后端开发 |
| 数据库怎么选 | 加载 parent → 路由到 数据库与存储 |
| 部署/架构问题 | 加载 parent → 路由到 通用架构与DevOps |

## SOUL.md 配合

SOUL.md 只需包含：一行触发规则（全栈开发关键词）+ 一行称呼规则（蛋工）。所有技术细节由本套件子 skill 承载。
