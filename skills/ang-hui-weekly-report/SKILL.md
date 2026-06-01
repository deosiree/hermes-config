---
name: ang-hui-weekly-report
description: 为昂惠生成工作周报。读取飞书文档《达人BD每日工作记录》，提取本周内容聚合后按四段结构生成。触发词：周报、weekly report、生成周报、昂惠周报。
version: 1.0.0
tags: [周报, weekly-report, feishu, ang-hui]
---

# 昂惠周报生成 (ang-hui-weekly-report)

> 来源：deosiree/cursor-config → md-skills/昂惠的工作周报

## 流程

### 步骤 1：从飞书读取文档

通过 Feishu OpenAPI 获取文档内容

- 文档 URL：https://zru9fxhvq5.feishu.cn/wiki/IbuLwEv7fituvMkrSaWc86CjncX
- 标题：达人BD每日工作记录
- 获取方法：source FEISHU_* from .env → get tenant_access_token → GET docx raw_content
- doc_token: IbuLwEv7fituvMkrSaWc86CjncX

### 步骤 2：提取本周内容

从文档中定位本周日期范围（如 "6.1-6.5第一周6月"），提取周一~周五的工作项
同时提取"下周计划"和策略段内容

### 步骤 3：聚合工作内容

按领域合并，最终 ≤10 条

| 领域 | 说明 |
|------|------|
| 抖音bd | 达人建联、挂车、直播带货 |
| 小红书pr | 种草达人、费用、笔记审核 |
| 综合达人运营 | 寄样跟进、出稿催稿 |
| 通用运营 | 周报、复盘、计划编制 |

### 步骤 4：生成周报

四段结构 + 资深BD口吻（避免"了解/学习/构思"，用"推进/梳理/产出/完成"）

### 步骤 5：写入文件 + 输出全文

写入本地并回复完整周报原文（代码块内）

## 关键约束

- 周报口吻：资深BD，体现对公司价值
- 工作内容项保留飞书原文，不编造
- 本周写进度百分比，下周不写
- 直接执行完整流程，不请求检查点确认
