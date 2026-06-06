# WSL 运行实例推送到 GitHub（无 Git 历史 / 无网络）

> 2026-06-05 会话沉淀：
> - 场景1：OpenWebUI 在 C盘 有 git 源，WSL ext4 只有运行实例（无 .git），推送到 GitHub
> - 场景2：WSL 有 .git 但直连 GitHub 网络不通（fetch/clone 全超时），Windows 副本可通过 Windows 网络推送
> - 两个场景共用同一中转思路：Windows 网络通，WSL 网络不通 → 通过 Windows 副本中转

## 场景

WSL 中运行着一个项目（如 OpenWebUI），需要推送到 GitHub。

**常见信号：**
- 用户说 "把这个跑着的推上去" / "把 WSL 实例推到 GitHub"
- WSL 路径存在 `package.json`/`requirements.txt` 等，但无 `.git`
- C盘 有完整 git 仓库，WSL 是纯拷贝
- WSL 有 `.git` 但 `git fetch/clone` 全超时

**注意：用户已手动 Fork 了 `open-webui/open-webui` 到 `deosiree/open-webui`。**

## 核心流程选择树

```
WSL 有 .git 且能 push 到 GitHub？
├── 是 → git push origin main（最简单）
└── 否
    ├── Windows 到 GitHub 网络通？
    │   ├── 是 → 方案 A：Windows 中转（见下文）
    │   └── 否 → 方案 B/C（备选）
    └── WSL 无 .git（纯拷贝）
        └── 方案 A：Windows 中转
```

## 方案 A：Windows 中转（推荐，WSL 网络不通时）

### 1. 确认 WSL 网络不通

```bash
git ls-remote git@github.com:user/repo.git HEAD    # 通（SSH 小包）
timeout 60 git fetch origin                          # 超时（大数据量）
timeout 60 git clone git@github.com:user/repo.git /tmp/test --depth=1
# exit 124 + 目录不存在 = 网络不通
```

### 2. 打包 WSL 副本（排除 .git）

```bash
cd /root/projects
tar czf /tmp/open-webui-bundle.tar.gz open-webui --exclude=open-webui/.git
```

### 3. 传到 C 盘

```bash
mv /tmp/open-webui-bundle.tar.gz /mnt/c/Documents/Repertory/personal/
```

### 4. Windows 端解压

```powershell
tar xzf C:\Documents\Repertory\personal\open-webui-bundle.tar.gz -C C:\Documents\Repertory\personal\ --strip-components=1
# 注意：node_modules 解压会失败（WSL symlink → Windows 不兼容），不影响代码
```

### 5. Windows 端初始化 git

```bash
cd C:\Documents\Repertory\personal\open-webui

# 创建 .gitignore（关键！必须在 git init 前创建）
echo "node_modules/" > .gitignore
echo "dist/" >> .gitignore
echo ".pnpm-store/" >> .gitignore

# 初始化
rm -rf .git
git init -b main
git config user.name "deosiree"
git config user.email "1692592987@qq.com"

# 添加文件（排除 .gitignore 后约 58 个文件，需要 >90s）
timeout 300 git add -A .

# 提交（diff 慢，需要 >60s）
timeout 300 git commit -m "Initial commit from WSL bundle"

# 重命名分支
git branch -m main

# 添加 remote
git remote add origin git@github.com:deosiree/open-webui.git

# 推送（远端 fork 有数千个提交，用 -f 强制覆盖）
git push -f -u origin main
# Windows 网络通常 2-3 分钟完成（300MB+ 数据）
```

## 方案 B：用户手动创建仓库后 WSL SSH 推送

```bash
# 用户在 GitHub 上手动创建仓库
cd /root/projects/open-webui
git remote add origin git@github.com:deosiree/open-webui-mod.git
git push -u origin main
```

## 方案 C：gh CLI + Personal Access Token

```bash
# 通过 HTTPS 推送（Windows 上运行 gh CLI）
# 需要用户生成 PAT（Settings → Developer settings → Personal access tokens）
gh auth login    # 登录后 gh auth setup-git 配置 git
git remote add origin https://github.com/deosiree/open-webui.git
git push -u origin main
```

## 坑位

| 坑 | 症状 | 解决 |
|----|------|------|
| node_modules 解压失败 | Windows tar 报 `Invalid argument` | 在 .gitignore 中排除 node_modules/ |
| git add/commit 超时 | 58 个文件要 90s+，diff 慢 | 给 300s timeout |
| push 被拒 | `remote contains work that you do not have locally` | `git push -f` 强制覆盖（fork 内容和本地一致，只是 commit hash 不同） |
| .gitignore 不生效 | node_modules 被 git 跟踪 | **先创建 .gitignore 再 git init**，或 `rm -rf .git && git init` |
| 分支名 master vs main | `git init` 默认 master | `git branch -m main` |
| WSL 文件数巨大 | 4920 个文件一次性 commit | 排除 node_modules 后只有 ~58 个文件 |
| gh CLI 无法创建仓库 | `gh repo create` 报错 | `gh` 需要 token，SSH 只能 push 不能 create repo |
| SSH 密钥 passphrase | `Permission denied (publickey)` | `eval $(ssh-agent -s) && ssh-add ~/.ssh/id_ed25519` |

## WSL 副本后续

WSL 副本已有 `.git`，remote 已配好（origin + upstream），Windows 推送后远端 commit hash 变了。

- WSL 只能 push，不能 fetch（网络不通）
- 拉取最新代码从 Windows 副本同步文件到 WSL
- Windows 副本是推送主力，WSL 副本是运行/开发主力

## gh CLI 与 SSH 的区别

- **`git push via SSH`**：SSH 密钥 + remote 地址即可，不需要 token
- **`gh repo create`**：需要 GitHub Token，SSH 无效
- **`gh auth login`**：需要 token，登录后 `gh auth setup-git` 可同时配置 git 和 API
- **结论**：push 已有仓库 SSH 够；创建仓库必须 token
