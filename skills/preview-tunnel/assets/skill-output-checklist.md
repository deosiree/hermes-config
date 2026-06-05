# skill 输出检查清单

## 基础结构

- [x] 存在 `README.md`
- [x] 存在 `SKILL.md`
- [ ] 存在 `template/`
- [ ] 存在 `assets/`
- [ ] 存在 `references/`
- [ ] 存在 `evals/`

## 资源分层

- [ ] `template/` 只放给人类评审和仿写的示例
- [ ] `assets/` 只放给 agent 按需读取的素材
- [ ] `references/` 只放长说明与背景解释
- [ ] 主 `SKILL.md` 没有堆放大段示例正文
- [ ] 任务说明、输出字段、边界条件没有全部下沉到 `template/`、`assets/` 或 `evals/`

## frontmatter 模式

- [x] 已声明本次采用"本地中文模式"
- [x] `name` 为中文「预览隧道」
- [x] `description` 为中文触发描述

## 引用与可读性

- [ ] 对内部支持文件的引用优先使用双链
- [ ] few-shot、模板说明、验收项中都能看到双链示例
- [ ] 主 `SKILL.md` 能直接读到任务、输入、输出、边界
- [ ] 主 `README.md` 能直接读到定位、结构职责、验收方式

## Markdown 结构自检

- [ ] 标题上下有空行
- [ ] frontmatter 结束后，正文首个标题前有空行
- [ ] 每个 Markdown 文件只有单一 H1 或无 H1
- [ ] 带 frontmatter 且属性已承载标题的文档，不再重复写正文总 H1
