---
name: pnpm依赖管理
description: 当需要配置、迁移或操作 pnpm workspaces 项目时使用。核心：pnpm 用 symlink → 不搬 node_modules。
---

# pnpm 依赖管理

## 为什么用 pnpm

- **符号链接架构**：`node_modules/` 内都是 symlink → `.pnpm/` 中央存储 → pnpm store
- **迁移免 node_modules**：copy 源码即可，到目标机器 `pnpm install` 重建
- **pnpm store 在 WSL ext4**：`~/.local/share/pnpm/store/v11`，不占用 NTFS

## monorepo 要求

1. 根目录有 `pnpm-workspace.yaml` 声明子包路径
2. 子包有唯一 `name`（不能和根同名）
3. 根 `package.json` 标记 `"private": true`
4. 启动命令用 `pnpm --filter <package> run <script>`

```yaml
# pnpm-workspace.yaml 示例
packages:
  - 'backend'
  - 'frontend'
```

```bash
# 启动后端
pnpm --filter @project/backend run server

# 启动前端
pnpm --filter frontend run dev

# 同时启动（需配置 concurrently）
pnpm dev
```

## 禁止

- ❌ 复制 `node_modules` 到新位置
- ❌ 在 `/mnt/c/` 下用 npm（pnpm 的 symlink 更适合 NTFS/WSL 混合场景）

## 踩坑清单

| 坑 | 触发条件 | 症状 | 修复 | 仍失败兜底 |
|----|----------|------|------|-----------|
| `.bin/vite` 是 shell 脚本 | `node .bin/vite` 启动 | 语法错误 | 用 `pnpm run dev` | 或用 `bash .bin/vite` |
| 旧 vite 进程占端口 | 重新启动服务 | 新服务静默 404 | 先杀残留进程 | `fuser -k 5173/tcp` 强制释放 |
| pnpm 需要 approve native builds | `pnpm install` | build 报错 | `pnpm approve-builds <pkg>` | 手动 npm install 该模块 |

## 操作后验证

```bash
# 验证依赖一致性
pnpm ls --depth=0

# 验证 symlink 结构正常
ls -la frontend/node_modules/vite | grep "\.pnpm"
# → 应显示 symlink 到 .pnpm/ 目录

# 验证 store 位置
pnpm store path
# → 应显示 /root/.local/share/pnpm/store/v11
```
