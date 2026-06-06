# WSL GitHub 下载替代方案

当 WSL 内 `git clone` / `curl` 到 GitHub 超时（WSL 网络层不通），但 Windows 网络正常时使用。

## 症状

```bash
git clone https://github.com/xxx/repo.git
# → fetch-pack: unexpected disconnect while reading sideband packet
# → 或 i/o timeout

# SSH 也一样
git clone git@github.com:xxx/repo.git
# → 同样超时

# 先确认不是 DNS 问题
dig github.com   # 能解析 → 是连接层问题
```

## 根因

WSL2 的虚拟化网络层与 Windows 宿主网络不是同一个路径，有时 GitHub 的 TCP 连接会卡死在 WSL 侧而 Windows 侧正常。

## 方案一：Windows git.exe 直接 clone（⭐ 首选，保 git 历史）

从 WSL 调用 Windows 的 git.exe，走 Windows 网络栈，保留完整 git 历史。

```bash
# 定位 Windows git.exe 路径
# 常见路径: /mnt/c/Program Files/Git/cmd/git.exe
# 或: /mnt/c/Program Files (x86)/Git/cmd/git.exe

# 直接执行（从 WSL 调用 Windows git）
"/mnt/c/Program Files/Git/cmd/git.exe" clone \
  --depth 1 \
  --single-branch \
  https://github.com/deosiree/open-webui.git \
  "C:\Documents\Repertory\1\open-webui"
```

> ⚠️ **关键注意事项**：
> - 路径参数用 Windows 格式 `C:\path`（不用 `/mnt/c/path`）
> - `--depth 1` 可大幅缩短下载时间，先 clone 再 `git fetch --unshallow`
> - 此方式不走 WSL 网络栈，完全绕过 WSL 网络问题
> - 如果 Windows 开了梯子（代理），Windows git.exe 会走代理；WSL 内的 git 不会

## 方案二：PowerShell 下载 zip（保 git 历史时作为备选）

```powershell
# Step 1: 用 PowerShell 下载 zip（走 Windows 网络）
powershell.exe -Command "
\$wc = New-Object System.Net.WebClient
\$wc.DownloadFile(
    'https://github.com/{owner}/{repo}/archive/refs/heads/{branch}.zip',
    'C:\\path\\to\\repo.zip'
)
Write-Output 'Downloaded OK'
"
```

```python
# Step 2: 用 Python 解压（WSL 侧，避免 9P 路径问题）
python3 << 'PYEOF'
import zipfile, os

zip_path = '/mnt/c/path/to/repo.zip'
extract_to = '/mnt/c/Documents/Repertory/personal/repo-tmp'

os.makedirs(extract_to, exist_ok=True)

with zipfile.ZipFile(zip_path) as z:
    z.extractall(extract_to)
    print(f'Extracted {len(z.namelist())} files')

# zip 内通常有一层目录 repo-main/，需要 mv 去掉版本后缀
PYEOF

# Step 3: 重命名并清理
mv repo-tmp/repo-main repo
rm -rf repo-tmp repo.zip
```

## 方案三：WSL 内配镜像源或代理

```bash
# 镜像源（走 Windows 代理时也可尝试，但 git 不走代理所以通常不行）
git config --global url."https://ghfast.top/".insteadOf "https://github.com/"

# 如果有代理
git config --global http.proxy http://127.0.0.1:7890
git config --global https.proxy http://127.0.0.1:7890
```

> ⚠️ 常见陷阱：`git config --global url.*.insteadOf` 会修改所有 github 仓库 URL。
> 如果是 private 仓库（如 fork 的），镜像源通常不支持 → 换方案一。

## 速度实测数据（2024-06）

| 方案 | 速度 | 适用场景 |
|------|------|----------|
| Windows git.exe 直接 clone | ~10.6 MB/s | 通用首选 |
| WSL + ghfast.top 镜像 | ~7.8 MB/s | 公开仓库 |
| WSL + ghproxy.net 镜像 | ~5.5 MB/s | 公开仓库 |
| WSL Python urllib | ~0.03 MB/s | 仅测速参考 |

## 注意

- zip 下载没有 `.git` 文件夹，需要用 `git init` 重新初始化或从别处复制 `.git`
- 大仓库（>200MB zip）可能触发 WebClient 默认超时，需设置超时
