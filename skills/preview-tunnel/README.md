# 预览隧道 — README

## 定位

本 skill 管理 Cloudflare Tunnel 预览的全生命周期：启动前端/后端服务 → 创建公网隧道 → 三杀关闭。

## frontmatter 模式

本次采用 **本地中文模式**：
- `name` 为中文「预览隧道」
- `description` 为中文触发描述

## 目录职责

| 路径 | 用途 |
|------|------|
| `SKILL.md` | 核心规则、流程、坑位 |
| `template/` | 给人看的命令操作示例模板（open/close/status） |
| `assets/` | 给 agent 按需读取的素材（frontmatter 模板、few-shot、检查清单） |
| `references/` | 长说明与背景解释（writing-skills 核心方法论、Markdown 格式规范） |
| `evals/` | 触发测试与输出验收 |

## 使用示例

```text
使用 预览隧道 为 requirements-pool 项目打开预览链接
```

```text
使用 预览隧道 关闭当前预览
```

## 维护说明

- 如果 `cloudflared` 升级了 CLI 参数，更新 `SKILL.md` 中的启动命令。
- 如果新增了预览方式（如 ngrok 替代），请同时更新 `template/` 下的命令示例。
- 修改模板后需同步更新 `assets/few-shot-example/` 中的成品示例。
