# 预览隧道 — few-shot 示例说明

## 示例结构

本目录包含一个完整 few-shot 示例 `SKILL.md`，覆盖：

1. **打开预览** — 杀残留 → 启后端 → 启前端 → 启 Tunnel → 验证
2. **关闭预览（三杀）** — 杀全部3进程 → 验证端口关闭

## 与 template/ 的关系

- `template/` 提供可复用的命令模板（含 `{{变量}}` 占位符）
- `assets/few-shot-example/` 提供完整成品示例（用真实项目名和链接）
- 建议先读 `template/` 理解命令结构，再用 `few-shot-example/` 看完整执行过程
