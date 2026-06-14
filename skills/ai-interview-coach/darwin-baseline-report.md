# Darwin 评估报告 · ai-interview-coach

> 基线评估：2026-06-14
> eval_mode: **dry_run**（8个 test-prompt 推演；未 spawn 子 agent 实写全文）

## 总分：69.8 / 100

## 9 维评分

| # | 维度 | 权重 | 分(1-10) | 得分 | 理由 |
|---|------|------|----------|------|------|
| 1 | Frontmatter 质量 | 7 | 9 | 6.3 | name/description/触发词齐全，≤1024字符，无空话尾巴，有version/tags/metadata |
| 2 | 工作流清晰度 | 12 | 7 | 8.4 | GREEN路由表清晰，但主SKILL未显式书写7步流程（下沉到intention子skill） |
| 3 | 失败模式编码 | 12 | 5 | 6.0 | RED段列出常见失败，关键约束6条，但缺显式 if-then fallback 表 |
| 4 | 检查点设计 | 6 | 4 | 2.4 | 无 🟢 CHECKPOINT / 🛑 STOP 等视觉标记；编排中有“询问是否重学”但非显性检查点 |
| 5 | 可执行具体性 | 17 | 7 | 11.9 | 入参表/数据索引/评分标准具体，但引导输出有“建议”软话 |
| 6 | 资源整合度 | 4 | 9 | 3.6 | 所有 referenced 子skill/references/templates路径均存在，无死链 |
| 7 | 整体架构 | 12 | 9 | 10.8 | RED/GREEN/REFACTOR 三段清晰，intention/feature/references 分层优雅，无AI腹废话 |
| 8 | 实测表现 | 23 | 7.3 | 16.8 | 3个 test-prompt 推演：happy path 7分，复习模式7分，无关查询8分 |
| 9 | 反例与黑名单 | 6 | 6 | 3.6 | “何时不用”表 + RED基线段，但缺独立“反模式/禁止行为”章节 |

## 结构短板（P0）

1. **Dim 4（2.4分）** — 缺少 🟢 CHECKPOINT / 🛑 STOP 视觉检查点标记
2. **Dim 3（6.0分）** — 缺少 if-then 三段式 fallback 表

## 实测推演（维度 8 · dry_run）

| test-prompt | 预期行为 | 判定 | 分 |
|-------------|----------|------|-----|
| 今天开始学习 | 路由到编排→ 7步流程 | pass | 7.0 |
| 复习 Q5 | 路由到复习计划→抽题策略流程C | pass | 7.0 |
| 什么是MCP协议？ | 不应触发，路由到 learning-assistant | pass | 8.0 |

## 建议优化方向

1. 给主SKILL加 if-then 三段式 fallback 表（文件不存在/评分冲突/连续跳过）
2. 给编排-每日学习流程 加 🟢 CHECKPOINT 标记
3. RED段升级为“🚫 反模式”独立章节
