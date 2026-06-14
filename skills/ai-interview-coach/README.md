# AI面试学习管家（ai-interview-coach）

管理6周递进式AI Agent面试备考，通过对话驱动的每日学习流程：抽题 → 考试 → 打分 → 引导学习 → 更新产出。

## 快速开始

```text
"今天开始学习"          → 读取当前进度 → 抽题 → 考试
"今天学 Day 3"          → 跳到指定天
"复习 Q5"               → 只考指定题
"今天休息"              → 跳过当天
"看进度"                → 输出学习统计
"全部复习"              → 从第1周开始逐题考
"跳到第3周"             → 跳周
```

## 数据文件在哪

Vault 根目录 `/mnt/c/Documents/Repertory/Hermes-Obsidian/AI面试/`：

| 文件 | 用途 | 权限 |
|------|------|------|
| `01-学习计划.md` | 6周计划 + 打卡表 | 读写 |
| `01-AI万能表达框架-实战面经.md` | Q1-Q12题库 | 只读 |
| `02-录音练习指引.md` | 评分标准 | 只读 |
| `03~07-*.md` | 周产出模版 | 读写 |

## 目录索引

| 目录 | 说明 |
|------|------|
| [SKILL.md](SKILL.md) | 主入口 |
| [intention-skills/](intention-skills/) | 编排、分析类子 skill |
| [feature-skills/](feature-skills/) | 考试、写入、更新类子 skill |
| [references/](references/) | 学习框架库、题库映射 |
| [scripts/](scripts/) | 辅助脚本 |
| [templates/](templates/) | 失败基线和成功快照 |
| [evals/](evals/) | 评估用例 |

## 临近 skill

`learning-assistant` · `QA转面经` · `conversation-summary`
