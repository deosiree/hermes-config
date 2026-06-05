---
name: git操作
description: 当需要在 Repertory 下操作 git 仓库时使用。核心：在 /mnt/c/ 下必须使用 git.exe，禁止用 WSL git。
---

# Git 操作

## 核心规则：使用 git.exe

因为仓库在 Windows 文件系统（NTFS）上，必须用 **Windows Git** 而非 WSL Git：

```bash
# ✅ 正确：用 git.exe（原生 NTFS，不走 9P 翻译层）
cd /mnt/c/Documents/Repertory/personal/my-project
git.exe status
git.exe add -A
git.exe commit -m "..."
git.exe push

# ❌ 错误：用 WSL git 操作 /mnt/c/ 下的文件
git status    # 走 9P → 慢
```

**为什么？** `git.exe` 是原生 Windows 进程，直接调用 NTFS API；WSL 的 Linux git 每次文件操作经过 Plan 9 翻译层，`git status` 等大量 stat 操作性能下降明显。

Git for Windows 路径：`/mnt/c/Program Files/Git/cmd/git.exe`（已安装 v2.48.1）

> 🔴 **CHECKPOINT** · Git 破坏性操作前确认：
> 1. 检查工作树是否干净：`git.exe status --porcelain` → 空才安全
> 2. 若是 `git.exe reset` / `git.exe checkout --` 类操作 → 先确保想保留的修改已 stash 或 commit
> 3. 若是 `git.exe push --force` → 确认没有其他人依赖当前分支
> 4. 确认后继续

## 跨文件系统迁移

当需要把 WSL 内项目搬到 `/mnt/c/Documents/Repertory/` 时：

1. **不要** `cp` / `tar` / `rsync` 跨越 WSL→/mnt/c/ 边界（经过 9P 极慢）
2. **正确做法**：用 `git.exe` 从远程 clone 到目标位置

```bash
cd /mnt/c/Documents/Repertory/personal/
git.exe clone git@github.com:your/repo.git
cd repo
pnpm install
```

**永远直接在 `/mnt/c/Documents/Repertory/` 下 clone，不要先 clone 到 WSL 再搬。**

## 操作后验证

```bash
# 验证仓库状态
git.exe status
# → 应在目标分支上，工作树干净

# 验证远程连通性
git.exe remote -v
git.exe fetch --dry-run 2>&1 | head -3
# → 应无错误输出

# 验证跨文件系统性能（首次 status 可能稍慢）
time git.exe status --porcelain | head -5
# → 不应超过 2 秒
```
