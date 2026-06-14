# Hermes 唯一真相源约定

## 背景

Hermes 配置曾有两个目录：
- `~/.hermes/` — 实际工作目录（3.4 GB，含运行时文件）
- `~/.hermes-config/` — git 备份镜像（30 MB，精简版）

两者内容曾不同步（config.yaml 版本差 3 个大版本），`.hermes-config` 是过期的。

## 现状

2026-06-14 合并完成：
- `~/.hermes/` 现在是 **唯一真相源**，自带 `.git` 仓库
- `~/.hermes-config/` 已删除
- 远端仓库不变：`git@github.com:deosiree/hermes-config.git`
- `~/.hermes/.gitignore` 排除了运行时文件（.env, cache, logs, gateway.pid 等）

## 对 agent 的约束

1. **不再引用 `.hermes-config/` 路径** — 所有配置/技能操作使用 `~/.hermes/`
2. **Git 操作在 `~/.hermes/` 下进行** — 不需要切到 `.hermes-config/`
3. **push hermes-config 时**：直接 `~/.hermes/` 下 add/commit/push，不需要再 `cp` 到 `.hermes-config/`
4. **hermes-machine-migration skill** 需要更新：只拷 `~/.hermes/` 即可

## 相关 git commits

- `4052c9dc` — gitignore: add runtime, cache, and state file exclusions
- `d9c02d6d` — docs: remove .hermes-config references, use ~/.hermes/ as truth source
