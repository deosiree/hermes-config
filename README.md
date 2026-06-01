# Hermes Agent Config — 戴尔爱马仕

跨机器同步 Hermes Agent 配置、Skills、脚本。

## 快速部署

```bash
# 1. 克隆
git clone git@github.com:deosiree/hermes-config.git ~/.hermes-config

# 2. 复制配置到 Hermes 目录
cp -r ~/.hermes-config/config.yaml ~/.hermes/config.yaml
cp -r ~/.hermes-config/skills/* ~/.hermes/skills/
cp -r ~/.hermes-config/scripts/* ~/.hermes/scripts/
cp -r ~/.hermes-cost-tracker/* ~/.hermes/cost-tracker/

# 3. 配置密钥
cp ~/.hermes-config/.env.example ~/.hermes/.env
# 编辑 ~/.hermes/.env 填入你的 API Key

# 4. 安装依赖
hermes setup

# 5. 重启
hermes gateway restart
```

## 目录结构

```
hermes-config/
├── .env.example           # 密钥模板（填入值后保存为 .env）
├── README.md              # 本文件
├── config.yaml            # Hermes 核心配置
├── SOUL.md                # Agent 人格设定
├── skills/                # 所有 Hermes Skills
├── scripts/               # 自定义脚本
└── cost-tracker/          # 费用追踪（pricing.json）
```

## 更新

```bash
cd ~/hermes-config
# 拉取最新配置
git pull

# 同步 skills、脚本等
rsync -a skills/ ~/.hermes/skills/
rsync -a scripts/ ~/.hermes/scripts/
rsync -a cost-tracker/ ~/.hermes/cost-tracker/
cp config.yaml ~/.hermes/config.yaml
```
