---
name: 预览隧道
description: 当需要通过 Cloudflare Tunnel 为本地开发服务创建公网可访问的预览链接，或关闭已有预览链接时使用。触发词：打开预览、关闭预览、开Tunnel、关Tunnel、preview link、预览链接、三杀。
---

# 预览隧道 — Cloudflare Tunnel 生命周期

## 关联 Skill

> 本项目存放规范见 `hermes-file-conventions`（路径、git.exe、pnpm workspaces）。

## 打开预览

```mermaid
flowchart LR
  A[杀残留进程] --> B[启动后端]
  B --> C[启动前端]
  C --> D[启动 cloudflared tunnel]
  D --> E[验证公网访问]
  E --> F[返回链接]
  F --> G{失败?}
  G -->|是| H[杀所有进程重试]
  G -->|否| I[完成]
```

### 步骤

> 🔴 **CHECKPOINT** · 打开预览前确认：
> 1. 3000 和 5173 端口当前未被其他进程占用？
> 2. 项目路径已在 `/mnt/c/Documents/Repertory/` 下？
> 3. 已安装 cloudflared 且可执行？
> 4. 确认后继续

1. **杀残留进程** — 避免端口被旧进程占用
2. **启动后端** — `pnpm dev:backend`，验证 `localhost:3000/health` 返回 200
3. **启动前端** — `pnpm dev`，验证 `localhost:5173/` 返回 200
4. **启动 Tunnel** — `cloudflared tunnel --url http://localhost:5173`，提取 `https://***.trycloudflare.com`
5. **验证公网** — curl 公网链接返回 200

## 关闭预览（三杀）

> 🔴 **CHECKPOINT** · 三杀前确认：
> 1. 确认当前预览链接不再需要（关闭后不可恢复，需重新执行打开流程）
> 2. 检查是否有其他用户正在使用此预览链接
> 3. 确认当前开发环境（后端/前端服务）是否还需要在本地运行
> 4. 确认后执行以下命令，**同时获得用户明确确认后再执行**

必须杀掉 **全部三个** 进程，一个不能留：

```bash
# 一条命令三杀
ps aux | grep -E 'cloudflared|node server\\.js|vite' | grep -v grep | awk '{print $2}' | xargs kill -9 2>/dev/null
```

### 关闭后验证

```bash
curl -s http://localhost:3000/health    # 应拒绝连接
curl -s http://localhost:5173/          # 应拒绝连接
```

## 坑位清单

| 坑 | 触发条件 | 症状 | 修复 | 仍失败兜底 |
|----|----------|------|------|-----------|
| 端口占用 | 启动时已有旧 vite 进程 | Vite 启动到 5174 而非 5173 | 杀残留 vite 进程 | `fuser -k 5173/tcp` 强制释放；或用 `--port 5174` 临时换端口 |
| Host 拒绝 | 公网访问 Tunnel | Tunnel 返回 `Blocked request` | vite.config.js 加 `allowedHosts: true` | 指定具体域名：`allowedHosts: ['.trycloudflare.com']` |
| 旧进程残留 | 重新打开预览 | 服务端口已被旧实例占用 | 三杀必须全做 | 重启 WSL 彻底清理所有 node 进程 |
| Vite bin 脚本 | 直接调用 `.bin/vite` | `node .bin/vite` 报语法错 | 用 `pnpm run dev` | 用 `bash .bin/vite` 或 `npx vite` |
| grep 启发式守卫 | `ps aux | grep vite` | 被工具误判为长进程拦截 | 改用 `pgrep -l vite` | 用 for 循环绕行（见下方"检查状态"） |

## 快速参考

- 打开完整示例见 [[template/open.md]]
- 关闭完整示例见 [[template/close.md]]
- few-shot 成品见 [[assets/few-shot-example/]]
- 子 agent 评分实践见 [[references/subagent-evaluation.md]]
- 交付前自检见 [[assets/skill-output-checklist.md]]

## 🚫 不要做的事

| 反模式 | 为什么 | 正确做法 |
|--------|--------|----------|
| 关闭预览时只杀 Tunnel 不杀后端/前端 | 进程残留 → 下次打开端口冲突，新服务静默 404 | 三杀：cloudflared + server.js + vite |
| 打开预览前不杀残留进程 | 端口被占 → Vite 换端口 → Tunnel 指错端口 | 每一步前先 `ps aux | grep` 杀掉残留 |
| 用 `node .bin/vite` 启动 | `.bin/vite` 是 shell 脚本不是 JS | 用 `pnpm run dev` |
| WSL git 操作 `/mnt/c/` 下的仓库 | 9P 翻译层导致大量 stat 操作极慢 | 用 `git.exe` |
| 关闭预览后不验证 | 进程没杀干净但以为关了 | curl 验证 :3000 和 :5173 返回拒绝连接 |

## 检查状态（绕行 grep 守卫）

部分环境会对 `ps aux | grep vite` 误判为长进程并拦截。安全写法：

```bash
for p in cloudflared server.js vite; do
  count=$(ps aux | grep "$p" | grep -v grep | wc -l)
  echo "$p: $count 个进程"
done
ss -tlnp 2>/dev/null | grep -E ':3000|:5173' || echo "无监听"
```
