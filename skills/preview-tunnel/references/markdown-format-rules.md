# Markdown 格式规则

## 标题

- 标题上下必须有空行
- frontmatter 结束后，正文首个标题前必须有空行
- 每个 Markdown 文件只有单一 H1 或无 H1
- 带 frontmatter 且属性已承载标题的文档，不再重复写正文总 H1

## 代码块

- 代码块、表格、列表与相邻标题之间必须有空行
- 代码块必须指定语言（bash/yaml/json/markdown 等）

## 双链

- 对内部支持文件的引用优先使用双链 `[[]]` 语法
- 双链示例：`[[template/open.md]]`、`[[assets/few-shot-example/]]`
