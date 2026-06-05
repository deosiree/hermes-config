# 全栈开发 Agent 使用示例

## 示例 1：RAG 项目起步

**用户**：「帮我搭一个 RAG 知识库项目」

**agent 判断流程**：
1. 输入「RAG」「知识库」→ 命中 `rag系统设计` → 路由到 [[../../feature-skills/rag系统设计]]
2. 加载 rag系统设计 skill 后，根据「起步推荐栈」给出具体的技术选型 + 项目脚手架
3. 涉及后端代码时 → 同时引用 [[../../feature-skills/前后端开发]]（API 部分）

## 示例 2：写一个 Agent

**用户**：「用 LangGraph 写一个能自动检索文档的 Agent」

**agent 判断流程**：
1. 输入「LangGraph」「Agent」→ 命中 `agent应用开发` → 路由到 [[../../feature-skills/agent应用开发]]
2. 加载后根据「Agent 架构模式」选择 ReAct + Tool Use 方式
3. 涉及 RAG 检索 → 同时引用 [[../../feature-skills/rag系统设计]]

## 示例 3：测试评估

**用户**：「帮我评估一下这个 RAG 系统的质量」

**agent 判断流程**：
1. 输入「评估」「RAG」「质量」→ 命中 `测试与质量评估` + `rag系统设计`
2. 主路由到 [[../../feature-skills/测试与质量评估]]，同时引用 [[../../feature-skills/rag系统设计]] 的 RAG 评估部分
