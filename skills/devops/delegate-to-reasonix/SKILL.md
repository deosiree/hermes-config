---
name: delegate-to-reasonix
description: 编码、读代码、改文件、技术问答时优先委派给 Reasonix 执行，利用 DeepSeek 前缀缓存降低 token 消耗。触发词：用 Reasonix、交给 Reasonix、委派 Reasonix、delegate to reasonix、reasonix run。
---

# Delegate to Reasonix

当收到需要**编码/分析/技术问答**的请求时，优先通过 `reasonix run` 委派给 Reasonix，利用其 Cache-First Loop（Immutable Prefix + Append-Only Log）实现 >95% 前缀缓存命中，大幅降低 token 消耗。

## 何时委派

- 写代码、改代码、debug
- 读代码库、分析架构
- 技术问答（为什么 X 这样工作）
- 文件操作（create/edit/refactor）
- 代码 review / diff 分析

## 何时不委派

- 纯 Gateway 操作（发消息、cron、skill 管理）
- 只需 Hermes 内置工具的轻量任务
- 系统配置修改（config.yaml、cron、skill）
- 跨平台消息转发/聚合

## 执行方式

```bash
# WSL 环境（单条任务）
cd /root/.hermes && reasonix run "用户的具体问题" 2>&1

# 指定项目目录
reasonix run "分析 src/auth.ts 的架构" --workdir /mnt/c/.../repo 2>&1

# 批量（一次会话中多个独立 task 可分批）
reasonix run "任务1" 2>&1 && reasonix run "任务2" 2>&1
```

**关键**：Reasonix 不会实际写文件到宿主文件系统（pitfall #8），其输出是 stdout text。需要使用 Hermes 的 `write_file` 或 `patch` 工具来持久化。

## 处理链

```
用户消息 → 判断是否编码类任务
        → 是 → reasonix run "任务" → capture stdout → 整理回复用户
        → 否 → Hermes 主模型直接处理
```

## 辅助脚本

参见 `[[autonomous-ai-agents/reasonix/SKILL.md]]` — Reasonix 完整用法和 pitfall 清单。

## 频率控制

- 单次委派：每次用户消息触发一次，不重复
- 批量任务：`&&` 串联多个 reasonix run（每个 timeout 120-180s）
- 长时间对话：每个 `reasonix run` 是新会话，不继承上下文

## 不做什么

| 反模式 | 为什么不行 |
|--------|-----------|
| 把 Reasonix 当 Hermes model provider 配 | Reasonix 没有 `/v1/chat/completions` 接口 |
| Hermes + Reasonix 同时跑同一任务 | 两套 Agent 各烧一份 token，更贵 |
| 用 `reasonix code` 交互式模式（PTY） | Hermes 的 PTY 层不稳定，Reasonix 文档明确禁用 |
| 不做 fallback 直接报错 | `reasonix run` 有时限/网络故障，应切换到 Hermes 主模型处理 |
