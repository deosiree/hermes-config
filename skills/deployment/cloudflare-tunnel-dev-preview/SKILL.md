---
name: cloudflare-tunnel-dev-preview
description: 在 WSL 上安装配置 Cloudflare Tunnel，为本地开发服务提供外网可访问的预览链接（trycloudflare.com）。配合 Git 工作流：Hermes/本地 Agent 开发 → push → 自动部署 → Tunnel 预览 → 手机验证。
---

# Cloudflare Tunnel 开发预览

为 WSL（迷你主机）上的本地开发服务提供外网可访问的临时预览链接。

## 触发词

`tunnel`、`预览`、`Cloudflare Tunnel`、`外网访问`、`trycloudflare`

## 安装

当 GitHub 直连不可用时（国内网络常见），通过 Windows 侧下载 Linux 二进制：

```bash
# 1. Windows PowerShell 下载 Linux 版
# 在 WSL 中执行：
cd /mnt/c/Users/Administrator/Downloads
powershell.exe -Command "
\$url = 'https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64'
\$output = 'cloudflared-linux'
Invoke-WebRequest -Uri \$url -OutFile \$output -TimeoutSec 60
"

# 2. 拷贝到 WSL
cp /mnt/c/Users/Administrator/Downloads/cloudflared-linux /usr/local/bin/cloudflared
chmod +x /usr/local/bin/cloudflared

# 3. 验证
cloudflared version
```

## 使用

### 快速隧道（开发预览）

```bash
# 将本地 3000 端口暴露到公网
cloudflared tunnel --url http://localhost:3000

# 输出:
# Your quick Tunnel has been created! Visit it at:
# https://xxx.trycloudflare.com
```

### 后台运行

```bash
# 使用 Hermes 的 background terminal
terminal(command="cloudflared tunnel --url http://localhost:3000", background=true)
```

## 完整开发预览流程

```
开发（Hermes / 本地 Agent）
  → git push 到 dev 分支
  → 迷你主机自动 pull → 编译 → 启动服务
  → cloudflared tunnel → https://xxx.trycloudflare.com
  → 链接发到手机微信 → 外网验证 ✅
```

## 与 Netlify 生产部署配合

| 阶段 | 工具 | 用途 |
|------|------|------|
| 开发预览 | Cloudflare Tunnel | 临时链接，代码反复改、反复预览 |
| 生产上线 | Netlify | 固定域名，用户访问 |

## 注意事项

- 免费的 trycloudflare.com 隧道没有 uptime 保证，仅用于开发预览
- 生产环境建议注册 Cloudflare 账号创建命名隧道（named tunnel）
- 隧道进程终止后链接失效，每次重启会生成新链接
