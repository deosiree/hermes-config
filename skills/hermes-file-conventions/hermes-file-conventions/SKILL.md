---
name: hermes-file-conventions
description: 文件落盘规范：项目仓库/文档/计划的存放路径与命名规则。当用户询问文件放哪、路径规范、项目目录、git clone 方式、pnpm 依赖管理或跨文件系统搬迁时，先加载本 skill 确认路径合规。触发词：文件放哪、路径规范、项目目录、git clone、归档、落盘、Repertory。不要触发：用户询问代码实现细节、调试报错、API 设计、业务逻辑问题。
tags: [file-conventions, paths, git, pnpm, file-ops]
---

# Hermes 文件放置规范

## 何时触发

| 用户说 | 触发？ | 理由 |
|--------|--------|------|
| "文件放哪" / "git clone 放哪" / "项目放哪" | ✅ | 路径查询 |
| "git clone 超时怎么办" | ✅ | 网络降级路径 |
| "pnpm install 报错" | ✅ | 依赖管理 |
| "帮我修这个 bug" | ❌ | 编码任务，走全栈开发 |
| "这个 API 怎么设计" | ❌ | 架构设计，不触发 |

## 快速判断表

| 用户意图 | 加载路径 |
|----------|----------|
| "文件放哪" / "路径规范" / "新建项目" / "存放位置" / "归档" | → 分析-文件现状 → 文件路径规范 |
| "git clone" / "git操作" / "克隆" / "push" / "提交代码" | → 路由-文件操作 → git操作 |
| "pnpm" / "安装依赖" / "workspace" / "monorepo" / "node_modules" | → 路由-文件操作 → pnpm依赖管理 |
| "搬迁" / "搬家" / "迁移" / "/mnt/c/" / "9P" / "NTFS" | → 路由-文件操作 → 跨文件系统搬迁 |
| "git clone 超时" / "网络下载失败" / "PowerShell下载" / "zip" / "WSL git clone 慢" / "Windows git clone 更快" | → 路由-文件操作 → 跨文件系统搬迁 |
| "WSL 实例推 GitHub" / "跑着的推上去" / "无 Git 历史的 WSL 项目推送" | → 参考 wsl-no-git-push-to-github |
| "规范类skill" / "SOUL" / "Soul规则" / "触发机制" / "加载skill" / "agent规则" | → 分析-文件现状 → 设计哲学 |

## 🔴 CHECKPOINT · 执行前必查

操作前按此顺序检查，**任一条件不满足则 STOP 向用户确认**：

| 操作类型 | 检查项 | 不满足时 |
|----------|--------|----------|
| 写入文件 | 路径是否在允许的目录内？ | 拒绝写入，告知用户正确路径 |
| git 写操作 | 工作树是否干净？ | `git status` 检查，有 uncommitted → 告知用户 |
| git 破坏操作 | reset / force-push / checkout | 先让用户确认，不自动执行 |
| 跨文件系统搬迁 | 是否涉及 Repertory 目录？ | 确认路径合规后再执行 |
| 删除文件 | 是否可恢复？ | 不自动删除，先告知用户 |

## 失败模式

| 触发条件 | 一线修复 | 仍失败兜底 |
|----------|----------|------------|
| 用户说"放桌面" | → 转为 WSL 路径 `/mnt/c/Users/<用户>/Desktop/` | 用户拒绝 → 询问用户最终确认 |
| Repertory 不存在 | 创建 `mkdir -p /mnt/c/Documents/Repertory/` | 磁盘空间不足 → 告知用户并建议清理 |
| Git clone 超时 | → 切换到 Windows git.exe 走 PowerShell 下载 zip | 仍失败 → 让用户手动下载并告知路径 |
| pnpm install 失败 | → 检查 node_modules 是否损坏，`rm -rf node_modules` 重试 | 仍失败 → 使用 `--shamefully-hoist=true` 降级 |
| 路径包含中文字符 | → 转为全英文路径写入 | 用户坚持中文名 → 告知风险后继续 |

## 反例黑名单

以下场景 **绝不加载本 skill**：
- ❌ 用户请求代码审查、Bug 修复、功能开发 → 全栈开发
- ❌ 用户询问 API 设计、接口定义 → 全栈开发
- ❌ 用户问"这个功能怎么做" → 全栈开发
- ❌ 用户问"帮我跑测试" → 终端执行，不触发文件规范
- ❌ 用户说"清空桌面" → 不是本 skill 职责范围

以下操作 **绝不自动执行**（必须用户确认）：
- ❌ `git reset --hard`、`git push --force`
- ❌ 删除 `node_modules/` 以外的项目文件
- ❌ 覆盖已存在的 Plan 文件
- ❌ 跨文件系统移动整个项目目录

## 核心路径规则

### 项目仓库
```
Windows:  C:\Documents\Repertory\
WSL:      /mnt/c/Documents/Repertory/
├── personal/       # 个人项目
├── sieyuan/        # 企业项目
├── opensource/     # 开源项目
├── forks/          # Fork 项目
└── experiments/    # 实验 demo
```

### 内部文件
```
/root/.hermes/
├── plans/          # 实施计划、架构备忘
├── skills/         # Skill 文件
├── scripts/        # 同步脚本
└── tmp/            # 临时文件（用完即删）
```

### 命名规则
```
[YYYY-MM-DD_]描述性名称.md
```
- 时间前缀可选，必须 `YYYY-MM-DD` 或 `YYYY-MM-DD_HHMMSS`
- 描述必须能一眼看出内容
- 中英文混合允许，中文优先

### 验证写入
```bash
ls -la /mnt/c/Documents/Repertory/personal/your-project
ls -la .hermes/plans/ | head -10
ls -la /home/hy/*.md 2>/dev/null && echo "⚠️ 发现 root 目录散落文件" || echo "✅ root 干净"
```