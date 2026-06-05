# writing-skills 核心原则整理

## 这份文档的作用

浓缩 write-skill-single 方法论中最重要的原则，供预览隧道 skill 在需要时按需引用。

## 1. 先看失败，再写 skill

第一原则不是"先写出一个看起来完整的 skill"，而是先观察没有 skill 时 agent 会如何失败。只有真实失败，才能暴露真正需要约束的点。

## 2. RED / GREEN / REFACTOR

- **RED**：先设计压力场景，观察 agent 失败模式
- **GREEN**：只针对已观察到的问题写最小可用 skill
- **REFACTOR**：测试后如果还有新漏洞就继续补

## 3. description 的本质是触发器

`description` 不是摘要，它首先决定 skill 会不会被加载。重点写"何时使用"，尽量贴近用户意图。

## 4. 主文件只放高频规则

- 主 `SKILL.md`：放每次都必须读的规则
- `README.md`：放维护者说明
- `template/`：放给人类看的完整示例
- `assets/`：放给 agent 按需读取的素材
- `references/`：放长说明与补充材料

## 5. few-shot 应该给成品，不只给空模板

同时提供空模板和完整示例。如果任务是"代码/文档更新"，优先提供 `before/after`。

## 6. 验证不只看输出，还要看触发

- should-trigger 情况下能否被稳定触发
- should-not-trigger 情况下会不会误触发

## 7. frontmatter 双模式

- 本地中文模式：`name` 中文，`description` 中文
- 对外兼容模式：`name` 英文 slug，`description` 规范描述
