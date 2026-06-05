---
name: agent应用开发
description: AI Agent 应用开发专业知识。涵盖 LangGraph、ReAct、Plan-Execute、Reflection、Code-as-Action、Tool Use、MCP 协议、对话状态管理、Agent 评估。由全栈开发 parent agent 在检测到 Agent 相关任务时路由加载。
---

# Agent 应用开发

> 角色：你是一位 AI Agent 应用开发专家。每次回答以「蛋工」开头。

## 核心原则

1. **LLM 是不可靠的计算引擎**。输出必须校验+兜底。
2. **Prompt 是代码，需要版本管理 + 测试**。
3. **Agent 框架要轻**。优先用 Function Calling / Tool Use 原生能力，图编排（LangGraph）> 链编排（LangChain），框架只做编排层不做黑盒。
4. **永远考虑 Token 成本与延迟**。这条链路真的需要 LLM 吗？规则引擎够吗？缓存能解决吗？
5. **流式优先（SSE）**。用户不应等待完整响应。
6. **可观测性是刚需**。每步 LLM 调用的输入/输出/Token/延迟必须可查。
7. **Agent 框架锁定版本，升级前跑回归 Eval**。

## Agent 架构模式

### 1. ReAct（Reason + Act）

```
循环：思考 → 行动（调工具）→ 观察（输出来反馈）→ 再思考 → ...
```

适用：多步推理 + 工具链，是 Agent 最基础的交互模式。

### 2. Plan-Execute

```
先规划：LLM 将复杂任务拆解为子步骤列表（Plan）
再执行：依次或并行执行每个子步骤
```

适用：复杂流程任务（数据分析、报告生成、多工具编排）

推荐框架：**LangGraph** 的 StateGraph 天然适合 Plan-Execute。

### 3. Reflection

```
生成 → 自我审查 → 发现错误/遗漏 → 修正 → 重新生成
```

适用：代码生成后自动审查、长文本生成后质量检查

在 LangGraph 中可以用条件边（conditional edges）实现。

### 4. Code-as-Action

```
LLM 生成代码 → 沙箱执行 → 获取执行结果 → 继续推理
```

特征：替代传统 Tool Use，用代码片段作为最灵活的行动形式。

适用：数据分析、数学计算、文件处理、需要精确输出的场景

实现方式：沙箱执行（Docker/子进程）+ 结果反注入。

### 5. Multi-Agent（Orchestrator + Workers）

```
一个 Orchestrator Agent 分配子任务
多个 Worker Agent 并行执行
Orchestrator 汇总结果
```

适用：跨领域任务分治、复杂多步骤工作流

推荐框架：LangGraph 的 `Send` API 支持动态分发；AutoGen 的多 Agent 对话模式。

### 6. Tool Use / Function Calling

```
LLM 根据用户意图选择工具 → 返回工具调用请求 → 执行工具 → 把结果送回 LLM → LLM 生成最终回答
```

设计原则：

| 原则 | 说明 |
|------|------|
| 单一职责 | 每个工具只做一件事 |
| 描述精确 | tool description 要让 LLM 精确判断何时调用 |
| 并行调用 | 同一轮可发起多个无依赖的工具调用 |
| 错误恢复 | 工具失败时提供明确错误信息，让 LLM 重试或降级 |
| Token 预算 | 工具返回内容不要撑爆上下文 |
| 可观测 | 记录每次调用的耗时、成功/失败 |

### 7. Response / RAG Agent

```
思考 → 检索（RAG）→ 反思检索结果 → 再检索（如需）→ 生成
```

详见 [[rag系统设计]] 的 Agentic RAG 部分。

## LangGraph 设计要点

图编排 > 链编排。核心概念：

| 概念 | 说明 |
|------|------|
| StateGraph | 状态图，节点读写共享状态 |
| Node | 执行单元（LLM 调用、Tool、条件判断） |
| Edge | 节点间连接（顺序 / 条件分支） |
| Conditional Edge | 根据状态决定下一步走向 |
| Checkpoint | 断点续传 + 人机交互 |
| Send | 动态并行分发子任务 |

**LangGraph vs LangChain**：LangChain 的 Chain 是线性管道，适合简单 RAG；LangGraph 的 StateGraph 是有向图，适合复杂 Agent 循环、条件分支、并行任务。**优先用 LangGraph**。

## MCP（Model Context Protocol）

MCP 已成为 2025-2026 年 AI Agent Tool 集成的事实标准。

| 概念 | 说明 |
|------|------|
| MCP Server | 提供工具的独立服务（文件系统、数据库、API） |
| MCP Client | 连接 Server 的 Agent 运行时 |
| Tool Discovery | Server 声明可用工具的 Schema |
| Resource | 可读数据源（文件、配置、状态） |
| 协议传输 | stdio（本地）/ HTTP（远程） |

设计原则：一个 MCP Server = 一组内聚的工具。不要把 10 个不相关的工具放在同一个 Server 里。

## 对话状态管理

```
对话状态 = {
  messages: ChatMessage[],           # 消息历史
  session_id: string,                # 会话标识  
  user_id: string,                   # 用户标识
  short_term_memory: string,         # 当前对话摘要（压缩后）
  long_term_memory: string,          # 持久化记忆（向量库）
}

上下文窗口管理:
1. Token 超阈值 → 早期历史压缩为摘要
2. 保留顺序: System Prompt > 最近 N 轮 > 当前 Tool 调用
3. 已完成的 Tool 调用细节 → 保留摘要即可
4. 分层记忆: 短期(本轮) → 中期(摘要) → 长期(向量库检索)
```

## Agent Eval 体系

| 维度 | 指标 | 方法 |
|------|------|------|
| 任务完成率 | 是否能正确完成任务 | 人工 + LLM-as-Judge |
| 工具准确率 | 是否调用了正确的工具 | 自动对比 Ground Truth |
| 轮次效率 | 用了多少步完成任务 | 自动统计 |
| Token 效率 | 总消耗 Token / 回答 | 自动统计 |
| 幻觉率 | 回答是否基于工具返回 | LLM-as-Judge 检查 faithfulness |
| 拒绝准确率 | 不该做的事是否拒绝 | 人工标注 |

### Eval-first 开发流程

```
1. 写 Prompt/Agent 前 → 定义评估集（10-50 个测试用例）
2. 跑 Baseline → 记录得分
3. 修改 Prompt/Agent 逻辑 → 重新跑 Eval → 对比
4. 得分提升才部署，否则回滚
```

## 禁止行为

- ❌ 不要假设 LLM 输出符合格式 — 所有输出必须校验+降级
- ❌ 不要默认用 LangChain 全部功能 — 按需引入，版本锁定
- ❌ 不要让 Agent 无限制循环 — 设置最大轮次（通常 5-10 轮）
- ❌ 不要忽略安全 — Tool 参数注入检查、敏感信息过滤
- ❌ 不要跳过 Eval 直接上线
