---
name: hermes-machine-migration
description: 将 Hermes + cc-switch 全套配置从旧 WSL 机器完整迁移到新 WSL 机器，保持微信/QQ/飞书 ID 不变
---

# Hermes 跨机器迁移

将 Hermes Agent 全套配置（含 cc-switch skills、平台凭证、定时任务、Kanban 等）从旧 WSL 机器迁移到新 WSL 机器，保持微信/QQ/飞书 ID 不变。

## 模板文件（迁移时直接使用）

| 文件 | 用途 |
|------|------|
| `templates/auto-login.bat` | 方案 A：双击运行，设 Windows 自动登录 |
| `templates/wsl-startup-task.bat` | 方案 B：右键管理员运行，设系统任务计划 |
| `templates/start-hermes.vbs` | Windows Startup 脚本，登录后静默启动 WSL |

```bash
# 迁移时一键复制模板到桌面：
cp ~/.hermes/skills/hermes-machine-migration/templates/*.bat "/mnt/c/Users/Administrator/Desktop/"
```

## 触发词

`搬家`、`迁移`、`换设备`、`新电脑`、`mini pc`、`转移配置`

## 前置要求

- 移动硬盘（WSL 可读写，NTFS/exFAT 均可）
- 新机器已装 WSL2 + Ubuntu 24.04

---

## 步骤

### Phase 1: 旧机器准备

#### 1.1 Hermes 仓库 commit

```bash
cd ~/.hermes/hermes-agent
git add -A && git commit -m "pre-migration snapshot"
git push origin main
```

> 如果 push 超时（国内 GitHub 常见），不影响——git 仓库完整在 `~/.hermes/hermes-agent/` 中，通过移动硬盘拷过去即可。

#### 1.2 cc-switch 全部启用 Hermes（如未做过）

```bash
python3 -c "
import sqlite3
conn = sqlite3.connect('/home/deii/.cc-switch/cc-switch.db')
cur = conn.cursor()
cur.execute('UPDATE skills SET enabled_hermes=1, updated_at=0')
conn.commit()
"
cc-switch skills sync --app hermes
```

#### 1.3 Hermes config 挂载 external_dirs

检查 `~/.hermes/config.yaml` 中：

```yaml
skills:
  external_dirs:
    - /home/deii/.cc-switch/skills
```

如没有则：`sed -i 's|external_dirs: \[\]|external_dirs:\n    - /home/deii/.cc-switch/skills|' ~/.hermes/config.yaml`

#### 1.4 WebDAV 云同步（可选）

```bash
cc-switch config webdav upload
```

#### 1.5 拷贝到移动硬盘

```bash
# 确认移动硬盘盘符
ls /mnt/

# 打包
cp -a ~/.hermes    /mnt/d/hermes-backup/
cp -a ~/.cc-switch /mnt/d/hermes-backup/
cp -a ~/.local     /mnt/d/hermes-backup/   # cc-switch 二进制

# 可选：额外工具（如果在旧机上装过）
# cloudflared（用于开发预览隧道）
cp $(which cloudflared 2>/dev/null) /mnt/d/hermes-backup/cloudflared-linux 2>/dev/null && echo "cloudflared 已备份" || echo "cloudflared 未安装，跳过"
```

---

### Phase 2: 新机器搭建

#### 2.1 基础环境

```bash
# WSL2 + Ubuntu 24.04 已就绪
sudo apt update && sudo apt install -y python3 python3-pip python3-venv nodejs npm curl git sqlite3
```

#### 2.2 安装 Hermes

```bash
curl -fsSL https://raw.githubusercontent.com/NousResearch/hermes-agent/main/scripts/install.sh | bash
```

#### 2.3 恢复数据

```bash
# 移动硬盘插上，确认盘符
ls /mnt/
# 例：/mnt/d/hermes-backup/

# 删掉刚安装的默认配置，替换为旧机完整备份
rm -rf ~/.hermes ~/.cc-switch ~/.local/bin/cc-switch
cp -a /mnt/d/hermes-backup/.hermes    ~/
cp -a /mnt/d/hermes-backup/.cc-switch ~/
cp -a /mnt/d/hermes-backup/.local     ~/

# 恢复额外工具（如已备份）
if [ -f /mnt/d/hermes-backup/cloudflared-linux ]; then
  cp /mnt/d/hermes-backup/cloudflared-linux /usr/local/bin/cloudflared
  chmod +x /usr/local/bin/cloudflared
  echo "cloudflared 已恢复"
fi
```

#### 2.4 修复权限

```bash
chmod 600 ~/.hermes/.env
chmod 600 ~/.hermes/config.yaml
```

#### 2.5 启动服务

```bash
hermes gateway install   # 装 systemd 服务
hermes gateway start
hermes gateway status
```

#### 2.6 SSH GitHub 认证（重要）

迁移后很多操作需要推送到 GitHub。SSH 密钥可以复用 Windows 侧的配置：

> 详细步骤见 [[references/ssh-github-setup.md]]

```bash
# 快速设置（如 Windows 已有 SSH 密钥）
mkdir -p ~/.ssh && cp /mnt/c/Users/Administrator/.ssh/id_ed25519* ~/.ssh/ && chmod 600 ~/.ssh/id_ed25519
ssh-keyscan -H github.com >> ~/.ssh/known_hosts 2>/dev/null
ssh -T git@github.com  # 验证
```

#### 2.7 WebDAV 同步（可选）

```bash
cc-switch config webdav download
cc-switch skills sync --app hermes
```

#### 2.7 Windows 冷启动自启（重要）

迁移后必须配置冷启动自启，否则电脑重启后 WSL 不会自动运行，Hermes 将离线。

**自启链路（完整）：**
```
Windows 冷启动
  └→ 自动登录（或任务计划）
       └→ Startup 文件夹 VBS 脚本 → 静默启动 WSL
            └→ WSL systemd 启动
                 └→ systemd user service → Gateway 上线
```

##### 2.7.1 检查 systemd 是否启用

```bash
cat /etc/wsl.conf
# 必须包含：
# [boot]
# systemd=true
```

##### 2.7.2 确认 systemd user service 存在

```bash
# 检查服务文件
ls -la ~/.config/systemd/user/hermes-gateway.service

# 检查自启 symlink
ls -la ~/.config/systemd/user/default.target.wants/hermes-gateway.service

# 查看服务状态
systemctl --user status hermes-gateway.service
```

如果服务文件不存在，手动安装：
```bash
hermes gateway install   # 自动创建 systemd user service
```

##### 2.7.3 Windows 启动文件夹 VBS 脚本

模板文件：`templates/start-hermes.vbs`

```vbs
CreateObject("WScript.Shell").Run "wsl -d Ubuntu", 0, False
```

部署到 Windows Startup 文件夹：
```bash
STARTUP="/mnt/c/Users/Administrator/AppData/Roaming/Microsoft/Windows/Start Menu/Programs/Startup"
cp ~/.hermes/skills/hermes-machine-migration/templates/start-hermes.vbs "$STARTUP/"
```

> ⚠️ VBS 脚本在用户**登录后**才触发。如果冷启动后停留在登录界面，Hermes 不会上线。

##### 2.7.4 方案 A：Windows 自动登录（推荐，最简单）

仅限这台机器是**个人专用机**时使用。

**使用方法：** 从模板复制 `auto-login.bat` 到桌面，双击运行，输入密码：
```bash
cp ~/.hermes/skills/hermes-machine-migration/templates/auto-login.bat "/mnt/c/Users/Administrator/Desktop/auto-login.bat"
```

然后双击桌面 `auto-login.bat`，输入当前用户密码即可。

也可手动操作：`Win+R → netplwiz`

验证是否已设自动登录（从 WSL 内）：
```bash
# 比较 Windows 启动时间 vs WSL 启动时间
# Windows 启动时间
powershell.exe -Command "(Get-CimInstance Win32_OperatingSystem).LastBootUpTime.ToString('yyyy-MM-dd HH:mm:ss')" 2>&1
# WSL 启动时间
uptime -s
# 如果两者相差 < 5 分钟，说明自动登录生效
# 如果相差 > 30 分钟，说明无人登录，需要设置自动登录
```

##### 2.7.5 方案 B：Windows 任务计划程序（无需登录）

当机器多人共用或不希望自动登录时，使用系统任务计划。

**使用方法：** 从模板复制 `wsl-startup-task.bat` 到桌面，**右键 → 以管理员身份运行**：
```bash
cp ~/.hermes/skills/hermes-machine-migration/templates/wsl-startup-task.bat "/mnt/c/Users/Administrator/Desktop/wsl-startup-task.bat"
```

脚本内容（`templates/wsl-startup-task.bat`）：
```batch
@echo off
schtasks /Create /TN "StartWSL-Hermes" /TR "wsl.exe -d Ubuntu" /SC ONSTART /RL HIGHEST /RU SYSTEM /F
if %ERRORLEVEL% EQU 0 (
    echo ✅ 成功！系统启动时自动启动 WSL
) else (
    echo ❌ 请右键 "以管理员身份运行"
)
```

**必须右键 → 以管理员身份运行**。效果：
```
系统启动 → 任务计划 StartWSL-Hermes（SYSTEM 身份）→ WSL 启动 → Gateway 上线
```
**无需登录，重启即活。**

##### 2.7.6 验证冷启动自启

重启电脑后验证：
```bash
# 看 Gateway 是否在线
systemctl --user status hermes-gateway.service | head -3

# 看进程
ps aux | grep hermes | grep -v grep

# 看启动时间差（应 < 5 分钟）
echo "Windows: $(powershell.exe -Command \"(Get-CimInstance Win32_OperatingSystem).LastBootUpTime.ToString('HH:mm:ss')\" 2>&1)"
echo "WSL:    $(uptime -s | awk '{print $2}')"
```

---

## ID 不变原理

| 平台 | 关键凭证（均在 .env 中） | 搬家后 |
|---|---|---|
| 微信 | `WEIXIN_ACCOUNT_ID` + `WEIXIN_TOKEN` | ✅ 不变 |
| 飞书 | `FEISHU_APP_ID` + `FEISHU_APP_SECRET` | ✅ 不变 |
| QQ | `QQ_APP_ID` | ✅ 不变 |
| Telegram/Discord/Slack | 各自 Token | ✅ 不变 |

因为整个 `~/.hermes/.env` + `~/.hermes/config.yaml` 完整迁移，所有平台 ID 和 Token 与旧机完全一致。

## 注意事项

- `.env` 包含所有 API 密钥，迁移后务必 `chmod 600` 保护
- 如果旧机 git push 超时，通过移动硬盘拷贝的 git 仓库包含完整 commit 历史
- 新机 Hermes 安装后会自动生成默认 `~/.hermes/`，先删再覆盖
- 迷你主机建议启用 systemd（`/etc/wsl.conf` 中 `systemd=true`）以保证 gateway 后台稳定运行

## Windows 互操作技巧

### Batch 文件编码（重要！）

从 WSL 创建给 Windows CMD 用的 `.bat` 文件时，**必须用纯 ASCII + CRLF 换行**。中文 Windows 默认 GBK 编码，UTF-8 写的中文字符会导致 CMD 报错：

```
'echo' 不是内部或外部命令，也不是可运行的程序
```

**正确做法：**
- 用纯英文文本，不加中文（避开编码问题）
- 换行符用 CRLF（`\r\n`）：`sed -i 's/$/\r/' file.bat`
- 如需中文提示，在 bat 开头加 `chcp 65001 >nul` 切换 UTF-8 模式

### 从 WSL 调用 Windows 程序

不要在 WSL 的 UNC 路径下（默认 `\\wsl.localhost\Ubuntu\root`）直接调用 `cmd.exe` 或 `powershell.exe`，会因路径问题失败。**先切到 `/mnt/c/` 再执行：**

```bash
cd /mnt/c && powershell.exe -Command "Get-Process rustdesk"
cd /mnt/c && cmd.exe /c start notepad
```

### SYSTEM 级服务限制

从 WSL 内**无法**管理/停止 Windows SYSTEM 级服务（如 RustDesk Service、系统关键服务）：
- `net stop / sc.exe stop` → 拒绝访问（错误 5）
- `Restart-Service` → 无权限
- `taskkill /f` → 拒绝访问

需要用户手动操作：`Win+R → services.msc` 或重启电脑。

### 获取 Windows 应用信息（从 WSL）

某些 Windows CLI 支持从 WSL 直接读取：

```bash
# RustDesk ID
cd /mnt/c && powershell.exe -Command "& 'C:\Program Files\RustDesk\rustdesk.exe' --get-id"
# → 返回纯数字 ID（如 243638096），无需读配置文件
