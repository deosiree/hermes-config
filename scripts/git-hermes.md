#!/usr/bin/env bash
# git-hermes.md
# .hermes/ Git 操作速查手册
# 生成时间: 2026-06-14

# ============ 基础命令 ============

# 查看当前状态
git status              # 哪些文件被跟踪/修改/未跟踪
git status --short      # 简短格式

# 查看改动
git diff                # 工作区未暂存的改动
git diff --cached       # 已暂存但未提交的改动
git log --oneline -10   # 最近 10 次提交

# 查看远端
git remote -v           # 远端地址
git log origin/main --oneline -5

# ============ 日常更新 ============

# 添加改动（推荐指定文件，不用 -A）
git add config.yaml
git add SOUL.md
git add scripts/*.py

# 提交
git commit -m "描述你的改动"

# 推送
git push origin main

# ============ 回退操作 ============

# 撤销暂存（保留工作区改动）
git restore --staged config.yaml

# 撤销工作区改动（恢复到最后一次提交）
git restore config.yaml

# 撤销最近一次提交（保留改动在工作区）
git reset --soft HEAD~1

# 彻底回退提交（丢弃所有改动）
git reset --hard HEAD~1

# 回退到指定 commit
git reset --hard abc1234

# ============ 查看历史 ============

# 查看某个文件的修改历史
git log --oneline -- config.yaml

# 查看某个文件的具体改动
git diff abc1234^..abc1234 -- config.yaml

# 查看两次提交之间的差异
git diff HEAD~3..HEAD -- config.yaml

# 查看谁在什么时候改了哪行
git blame config.yaml

# ============ 分支管理 ============

# 创建新分支
git checkout -b my-change

# 切换到已有分支
git checkout main

# 删除本地分支
git branch -d my-change

# 查看所有分支
git branch -a

# ============ 远程操作 ============

# 拉取远端更新
git pull origin main

# 推送到远端
git push origin main

# 强制推送（⚠️ 会覆盖远端）
git push --force origin main

# 查看远端状态
git fetch origin
git status -v           # 对比本地和远端的差异

# ============ 文件状态速查 ============

# 文件状态含义
git status
#   M 已跟踪已修改
#   A 已暂存待提交
#   ?? 未跟踪（不受 git 管理）

# 被 .gitignore 排除的文件不会出现在 git status 里
# 不确定某个文件是否被忽略：
git check-ignore -v config.yaml   # 如果输出规则，说明被忽略

# ============ 安全操作清单 ============

# 每次 git add -A 之前，先 git status 确认不会误加敏感文件

# 1. 先检查
git status

# 2. 再暂存
git add <具体文件>

# 3. 再确认
git diff --cached

# 4. 再提交
git commit -m "描述"

# 5. 再推送
git push origin main

# ============ 常见问题 ============

# Q: 误加了 .env 怎么办？
git rm --cached .env
echo ".env" >> .gitignore
git add .gitignore
git commit -m "remove .env from tracking"

# Q: 误提交了不该提交的文件？
git rm -r --cached <文件>
git commit -m "remove sensitive file"

# Q: 远端和本地不同步？
git fetch origin
git diff origin/main...HEAD  # 看差异
git pull origin main          # 合并更新

# ============ 工作目录 ============

# 始终在 ~/.hermes/ 下操作
cd ~/.hermes

# 远端仓库: git@github.com:deosiree/hermes-config.git
# 被 .gitignore 排除的文件:
#   .env, .env.local
#   gateway.pid, gateway.lock, gateway-startup.log, auth.lock
#   cache/, audio_cache/, bin/, logs/, node/
#   cron/ (runtime), kanban.db, .env.local
#   hermes-agent/ (子模块), weixin/, lsp/
#   .hub/, .curator_state, .usage.json*, .bundled_manifest
#   channel_directory.json, feishu_seen_message_ids.json
