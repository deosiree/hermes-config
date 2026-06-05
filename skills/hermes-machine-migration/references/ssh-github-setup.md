# SSH GitHub 设置（迁移后）

迁移到新机器后，GitHub 推送需要 SSH 密钥。

## 用 Windows SSH 密钥

新 WSL 的 Windows 侧通常已有 SSH 密钥（装在 Administrator 账户下）：

```bash
mkdir -p ~/.ssh
cp /mnt/c/Users/Administrator/.ssh/id_ed25519 ~/.ssh/
cp /mnt/c/Users/Administrator/.ssh/id_ed25519.pub ~/.ssh/
chmod 600 ~/.ssh/id_ed25519
chmod 644 ~/.ssh/id_ed25519.pub
ssh-keyscan -H github.com >> ~/.ssh/known_hosts 2>/dev/null

# 验证
ssh -T git@github.com
# → Hi your-username! You've successfully authenticated...
```

## 如果 Windows 侧没有 SSH 密钥

```bash
ssh-keygen -t ed25519 -C "your-email@example.com"
cat ~/.ssh/id_ed25519.pub
# 复制输出，添加到 https://github.com/settings/keys
```

## 验证后

```bash
git remote -v  # 检查 remote 是否为 git@github.com:
# 如远 是 HTTPS 可改为 SSH:
# git remote set-url origin git@github.com:user/repo.git
```
