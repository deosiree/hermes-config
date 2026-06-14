---
name: 写入-学习记录
description: 在周产出模版的"学习笔记区"追加今日学习记录。只追记不篡改。
---

# 核心任务

在对应周的产出模版（如 `03-LangGraph进阶指南.md`）的"学习笔记区"追加今日学习记录。

## 何时触发

- `编排-每日学习流程` Step 7
- 用户说"我完成了Day X的产出"

## 必读

- `../references/operating-guide.md` —— 更新约束

## 输入

| 参数 | 说明 |
|------|------|
| week | 当前周次（1-6） |
| day | 当天天数（1-7） |
| date | 日期字符串 |
| questions | 题目列表 `[{id, title, userAnswer, score, suggestion}]` |
| 今日学习内容 | Step 5 的引导结果 |

## 流程

1. 根据 week 选择对应产出模版：
   - 第1周 → `03-LangGraph进阶指南.md`
   - 第2周 → `04-RAG管线优化报告.md`
   - 第3周 → `05-MCP协议学习笔记.md`
   - 第4周 → `06-Agent评估与可观测性.md`
   - 第5周 → `07-系统设计文档集.md`
   - 第6周 → `03-LangGraph进阶指南.md`（复用文件，追加到最后）
2. 在 `## 📝 学习笔记区` 下追加内容：

```markdown
### Day {day}: {今日学习内容标题}

**学习时间**：{date}
**产出状态**：✅

**模拟考试**：
- Q{id}：{title}
- 用户回答摘要：（{userAnswer}）
- 评分：{score}/5
- 改进建议：{suggestion}
```

3. 更新产出清单中对应 Day 的状态为 ✅

## 关键约束

- **不删除**现有学习笔记区任何内容
- **不修改**学习笔记区之外的任何部分
- 若当天已有记录 → 追加不覆盖

## 输出

```json
{
  "updatedFile": "03-LangGraph进阶指南.md",
  "appendedDay": 1,
  "status": "appended"
}
```
