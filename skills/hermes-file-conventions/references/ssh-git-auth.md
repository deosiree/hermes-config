# SSH Git 认证设置（Windows → WSL 桥接）

> 2026-06-05 会话沉淀：推送 hermes-agent 仓库时发现 WSL HTTPS 推送 TLS 中断，改用 SSH。

## 场景

WSL 中的 Linux git 需要操作远程 GitHub 仓库（如推送代码、拉取更新），但：
- `git.exe`（Windows Git）只能处理 `/mnt/c/` 下的仓库，无法操作 WSL ext4 路径
- WSL git 的 HTTPS 推送可能出现 `GnuTLS recv error (-110): The TLS connection was non-properly terminated`
- WSL 原生没有 SSH 密钥配 GitHub

## 解决方案：复用 Windows SSH 密钥

Windows 侧（用户的 Windows 账号）通常已有 SSH 密钥配置到 GitHub。直接拷贝到 WSL：

```bash
# 确认 Windows SSH 密钥存在
ls /mnt/c/Users/*/.ssh/id_ed25519

# 拷贝到 WSL
mkdir -p ~/.ssh
cp /mnt/c/Users/Administrator/.ssh/id_ed25519* ~/.ssh/
chmod 600 ~/.ssh/id_ed25519
chmod 644 ~/.ssh/id_ed25519.pub

# 拷贝 known_hosts 避免首次连接警告
cp /mnt/c/Users/Administrator/.ssh/known_hosts ~/.ssh/ 2>/dev/null

# 测试连接
ssh -T git@github.com
# 预期输出: "Hi deosiree! You've successfully authenticated..."
```

## 如果密钥有 passphrase

需要在 WSL 中启动 ssh-agent：

```bash
eval $(ssh-agent -s)
ssh-add ~/.ssh/id_ed25519
# 输入 passphrase
```

## 坑位

| 坑 | 症状 | 解决 |
|----|------|------|
| 密钥文件权限不对 | `Permissions 0644 for 'id_ed25519' are too open` | `chmod 600 ~/.ssh/id_ed25519` |
| known_hosts 缺失 | `The authenticity of host 'github.com' can't be established` | `ssh -o StrictHostKeyChecking=accept-new git@github.com` |
| Windows 用户不是 GitHub 用户 | SSH 认证通过但 git push 被拒 | 检查 GitHub SSH Keys 设置页，确认公钥已添加 |
| 密钥拷贝后不生效 | `Permission denied (publickey)` | 确认拷贝的是 `id_ed25519`（私钥）和 `id_ed25519.pub`（公钥），两个都要 |

## 远程仓库配置

```bash
# 添加 SSH remote
git remote add myremote git@github.com:deosiree/repo.git

# 将 HTTPS remote 改为 SSH
git remote set-url origin git@github.com:deosiree/repo.git

# 推送
git push myremote main
```
