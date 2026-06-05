# WSL Cloudflared 安装记录

## 环境
- WSL Ubuntu 24.04 on Windows 11
- 迷你主机 凌壹 N150
- GitHub 直连不可用（国内网络）

## 安装方式：Windows 侧下载 → 拷贝到 WSL

因为 GitHub releases 从 WSL 内下载超时，但 Windows 侧 `Invoke-WebRequest` 可以正常下载。

```powershell
# Windows PowerShell
$url = 'https://github.com/cloudflare/cloudflared/releases/download/2026.5.2/cloudflared-linux-amd64'
Invoke-WebRequest -Uri $url -OutFile cloudflared-linux -TimeoutSec 60
```

文件大小约 37MB（Linux 静态编译，含 debug_info）。

```bash
# WSL 内
cp /mnt/c/Users/Administrator/Downloads/cloudflared-linux /usr/local/bin/cloudflared
chmod +x /usr/local/bin/cloudflared
```

## 版本
当前安装：cloudflared 2026.5.2 (built 2026-05-27)
查看最新版：`https://api.github.com/repos/cloudflare/cloudflared/releases/latest` → `tag_name`
