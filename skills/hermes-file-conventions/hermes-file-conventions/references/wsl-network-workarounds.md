# WSL 网络降级方案

当 WSL 直连 GitHub（HTTPS/SSH）或 npm registry 超时时使用。

## 症状

- `git clone` 抛出 `fetch-pack: unexpected disconnect` 或 `i/o timeout`
- `pnpm install` 出现 `Tarball download average speed < 50 KiB/s` 告警
- `curl` 下载超时

## 根因

WSL 的网络栈在部分 Windows 网络环境下（企业防火墙/ISP限速/9P协议开销）对 GitHub/npm registry 的连接不稳定。同一时间 Windows 原生网络（PowerShell/cmd）通常正常。

> 🔴 **WSL 代理陷阱**：WSL 内的 `git`、`curl`、`wget` 等 CLI 工具**不走** Windows 的代理设置。
> Python urllib 可能走代理（取决于代理工具配置），但 git 不会。
> 即使 `git config --global http.proxy http://127.0.0.1:7890`，如果 Windows 代理端口不监听 WSL 侧（172.x.x.x），也连不上。

## 降级方案

### GitHub 仓库：PowerShell 下载 zip

```bash
# 1. 用 PowerShell 下载 zip（走 Windows 网络栈）
powershell.exe -Command "
\$wc = New-Object System.Net.WebClient
\$wc.DownloadFile('https://github.com/owner/repo/archive/refs/heads/main.zip', 'C:\\path\\to\\repo-main.zip')
Write-Output 'Downloaded OK'
"

# 2. Python 解压（避免 9P 文件系统兼容问题）
python3 -c "
import zipfile, os
zip_path = '/mnt/c/.../repo-main.zip'
extract_to = '/mnt/c/.../repo-tmp'
os.makedirs(extract_to, exist_ok=True)
with zipfile.ZipFile(zip_path) as z:
    z.extractall(extract_to)
    print(f'Extracted {len(z.namelist())} files')
"

# 3. 重命名并清理
mv repo-tmp/repo-main repo
rm -rf repo-tmp repo-main.zip

# 4. 可选：初始化 git（需要 git 历史时单独拉 .git）
(cd repo && git init && git add -A && git commit -m "init from zip")
```

**缺点**：无完整 git 历史。适合快速看代码/本地开发，需要 git 历史时等网络恢复。

### npm/pnpm 依赖：容忍低速

pnpm 能自动重试，最终能下完。只有长期 `< 10 KiB/s` 时才需干预：
- 远程桌面到 Windows，在 WSL 终端里手动跑 `pnpm install`
- Windows 端换国内镜像源（如 npmmirror）

## 何时放弃 WSL 直连

当以下 3 种方式都失败时，放弃 WSL 直连：
1. `git clone <HTTPS>` — i/o timeout
2. `git clone <SSH>` — sideband packet disconnect
3. `curl -L` — download timeout

→ 换 PowerShell 下载或换网络环境（手机热点）。
