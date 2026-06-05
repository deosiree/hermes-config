---
name: podcast-writing-pitfalls
description: Documents the banned-label substring-match trap in validate-podcast-md.py for the 文档转播客 workflow. Banned labels `定义：` `问题：` `解决：` `价值：` are substring-matched and catch natural-language questions. Run a full-text search before validation.
---

# Podcast Writing Pitfalls (Validator Trap Reference)

This skill documents the behavior of `validate-podcast-md.py`'s banned-label check for the "文档转播客" podcast script workflow.

## The Trap: Substring Matching

The validator's banned label check is **substring matching** (`if label in text`), NOT exact matching.

This means:
- `问题：` matches "第一个问题：让它写什么？" (a natural question)
- `定义：` matches any sentence containing "定义："
- `解决：` / `价值：` behave the same way

## Pre-Validation Checklist

After writing a podcast script, full-text search for these four patterns:

- `定义：`
- `问题：`
- `解决：`
- `价值：`

Replace with safe colloquial alternatives:

| Banned | Safe Alternative |
|--------|-----------------|
| `定义：` | `本质是：` / `说白了就是：` |
| `问题：` | `核心决策：` / `关键话题：` / `首要任务：` |
| `解决：` | `应对方式是：` / `做法是：` |
| `价值：` | `意义在于：` / `关键句：` |

## Context

This is step 8 of the 文档转播客 workflow (write draft → validate). Must pass before proceeding to TTS generation.
