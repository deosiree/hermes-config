# Hermes 目录结构规范

> 来源：Hermes Agent 官方 SKILL.md + `plan` skill + `writing-plans` skill 整理

## 官方 Key Paths（`~/.hermes/`）

```
~/.hermes/                         # $HERMES_HOME
├── config.yaml                    # 主配置
├── .env                           # API keys / 密钥
├── SOUL.md                        # 核心身份 / 灵魂（可选，手动创建）
├── agent_persona.md               # 行为风格 / 语气规则（可选，手动创建）
├── skills/                        # 已安装的技能
│   ├── <category>/
│   │   └── <name>/
│   │       ├── SKILL.md
│   │       ├── references/
│   │       ├── templates/
│   │       └── scripts/
│   └── ...
├── profiles/                      # 多 profile 配置
│   └── <name>/
├── plans/                         # 计划文档（plan skill 约定）
├── sessions/                      # 会话路由索引 + 转储
├── state.db                       # SQLite 会话仓库
├── logs/                          # Gateway 日志
├── auth.json                      # OAuth tokens
├── scripts/                       # 用户自定义脚本（如 sync-cursor-skills.sh）
├── cron/                          # 定时任务状态
└── hermes-agent/                  # 源码（git 安装时才有）
```

## 计划文件放置规范

| 来源 | Skill | 路径 | 命名 |
|------|-------|------|------|
| Hermes 内建 | `plan` | `.hermes/plans/` | `YYYY-MM-DD_HHMMSS-<slug>.md` |
| Superpowers | `writing-plans` | `docs/plans/` | `YYYY-MM-DD-feature-name.md` |

**区别：**
- `.hermes/plans/` → 私有的、agent 内部使用的计划，不会被 git commit
- `docs/plans/` → 随项目代码提交的文档化计划，给团队看

## 配置文件层次（按优先级从高到低）

1. `SOUL.md` — 核��身份，不可动摇的本质，每次会话加载
2. `agent_persona.md` — 行为风格、语气规则、特殊禁忌
3. `config.yaml` — 模型/工具集/安全等技术配置
4. Skills (`SKILL.md`) — 可复用的流程知识，技能
5. Memory (`USER.md` / `MEMORY.md`) — 用户偏好和事实

## 双联引用模式

Agent Persona 中通过指令引用 skill：

```
# 在 agent_persona.md 或 SOUL.md 中写入：
"落盘文件前，先执行 document-organization skill 确认路径合规"
```

这样 Persona 定义"何时触发"，Skill 定义"如何执行"，两者解耦。
