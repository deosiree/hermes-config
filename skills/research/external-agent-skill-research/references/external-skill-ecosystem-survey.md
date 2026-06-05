# 外部 Agent Skills 生态调研 (2026-06)

本文件记录 2026 年 6 月对主流 Agent Skill 开源项目的调研结果，供后续评估时直接参考，避免重复搜索。

## alirezarezvani/claude-skills

**URL**: https://github.com/alirezarezvani/claude-skills
**Stars**: 17.1k ⭐ | **Forks**: 2.3k
**License**: MIT

### Hermes 兼容性

**直接兼容。** 项目自带 `.hermes/skills/claude-skills/` 目录（symlink 到主 skills 池），安装方式：

```bash
python scripts/sync-hermes-skills.py
```

### 规模

- 338 skills, 16 领域
- 51+ agents, 87+ 命令, 7 种 personas
- 533 CLI 脚本（纯 stdlib，零依赖）
- 676 份参考文档

### Skills 分布

| 领域 | 数量 | 亮点 |
|------|------|------|
| Engineering (POWERFUL) | 78 | agent-designer, RAG architect, CI/CD builder, MCP builder, PR review, security-guidance, codebase-onboarding |
| Engineering (Core) | 51 | 架构/frontend/backend/QA/DevOps/SecOps |
| Product | 17 | PM, UX 研究, landing page, analytics |
| Marketing | 46 | SEO/AEO, CRO, growth, 8 个 pod |
| Productivity | 6 | capture, email, handoff, reflect, andreessen |
| Research (Academic) | 8 | litreview, grants(NIH), dossier, patent, notebooklm |
| C-Level Advisory | 66 | 全 C-suite 角色 + founder-mode |
| 其他 | ~60 | Finance, Compliance, Business Ops 等 |

### POWERFUL 工程 skills 亮点

- `agent-designer` — 多 Agent 编排、tool schema、性能评估
- `ci-cd-pipeline-builder` — 分析代码栈 → 生成 GitHub Actions/GitLab CI
- `mcp-server-builder` — 从 OpenAPI 构建 MCP Server
- `pr-review-expert` — PR 审查 + 影响范围分析 + 安全扫描 + 覆盖率
- `api-design-reviewer` — REST API lint + 破坏性变更检测
- `codebase-onboarding` — 代码库 → 新人文档
- `security-guidance` — PreToolUse hook 安全审查
- `skill-security-auditor` — 安装前扫描 skill 安全性
- `performance-profiler` — Node/Python/Go 性能分析
- `observability-designer` — SLO 设计 + 告警优化

### 特别模式

- **Personas**: Startup CTO / Growth Marketer / Solo Founder — 预配 skill 组合 + 沟通风格
- **Orchestration**: Solo Sprint / Domain Deep-Dive / Multi-Agent Handoff / Skill Chain 四种编排模式
- **SKILL-AUTHORING-STANDARD.md**: 自有 skill 编写标准

---

## VoltAgent/awesome-agent-skills

**URL**: https://github.com/VoltAgent/awesome-agent-skills
**Stars**: 24k ⭐ | **Forks**: 6.9k
**License**: MIT

### Hermes 兼容性

**通用 SKILL.md 格式**，可手动同步。无直接 Hermes 安装脚本。

### 规模

- 1424+ skills（持续增长）
- 来源：**官方 dev 团队出品**，非 AI 批量生成
- 部分来源有自己的 GitHub 仓库（如 `angular/skills`），部分通过 `officialskills.sh` 托管

### 主要技能来源

| 来源 | 值得关注的 skills |
|------|------------------|
| **Anthropic** 官方 | frontend-design, webapp-testing, skill-creator, mcp-builder, pdf/pptx/xlsx, canvas-design |
| **Vercel** 工程团队 | react-best-practices, next-best-practices, web-design-guidelines, composition-patterns |
| **Cloudflare** 团队 | agents-sdk, workers-best-practices, durable-objects, web-perf, wrangler |
| **Stripe** 团队 | stripe-best-practices, upgrade-stripe |
| **Trail of Bits** | 安全审查 skills（具体名待查阅） |
| **Google** Labs (Stitch) | gemini-api-dev, gemini-live-api-dev, vertex-ai-api-dev |
| **HashiCorp** (Terraform) | terraform-style-guide, terraform-test, refactor-module 等 11 个 |
| **Firecrawl** 团队 | firecrawl-build, firecrawl-build-scrape, firecrawl-build-search |
| **Angular** 官方 | angular-developer, angular-new-app |
| **Sanity** 团队 | sanity-best-practices, seo-aeo-best-practices |
| **ClickHouse** | clickhouse-best-practices, clickhouse-architecture-advisor |
| **Neon** | neon-postgres, claimable-postgres |
| **Netlify** 团队 | netlify-functions, netlify-edge-functions 等 12 个 |

---

## anthropics/claude-plugins-official

**URL**: https://github.com/anthropics/claude-plugins-official
**Stars**: 29k ⭐ | **Forks**: 3.1k
**License**: Apache 2.0

### Hermes 兼容性

**不兼容。** 使用 Claude Code 专有 `.claude-plugin/plugin.json` 格式 + `/plugin install` 命令系统，无法直接用于 Hermes。

### 结构

```
plugins/          — 35+ 内部 Anthropic 维护的插件
external_plugins/ — 15 个第三方插件（context7, playwright, github, telegram 等）
```

### 值得参考的工作流

**feature-dev** — 7 阶段开发工作流（可落地为 Hermes skill 理念）：
1. Discovery — 澄清需求
2. Codebase Exploration — 2-3 个 explorer agent 并行
3. Clarifying Questions — 补全边角、异常、兼容性
4. Architecture Design — 2-3 个 architect agent 并行出方案对比
5. Implementation — 批准后编码
6. Quality Review — 3 个 reviewer agent 并行审查
7. Summary — 完整总结

**hookify** — 自然语言 Hook 配置（理念可学）：
- 说 "当我执行 rm -rf 时警告我" 自动生成 hook
- 支持 bash/file/stop/prompt 事件类型
- 支持 warn / block 动作

---

## ComposioHQ/awesome-claude-skills

**URL**: https://github.com/ComposioHQ/awesome-claude-skills
**Stars**: 63k ⭐
**类型**: awesome list（目录索引，非实际 skills 文件）

实际 skills 已基本被 VoltAgent/awesome-agent-skills 覆盖。
