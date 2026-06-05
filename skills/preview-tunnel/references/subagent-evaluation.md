# 子 Agent 评分实践指南

## 背景

Darwin Phase 1/2 需要独立子 agent 评分（dim8 实测表现），避免「自己改自己评」的偏差。

## 关键限制

子 agent（`delegate_task`）**无法调用 `skill_view()`** —— 没有 `<available_skills>` 上下文。评测用的 skill 内容必须由父 agent 主动传入。

## 推荐做法

### 方案 A：父 agent 传 content + 子 agent 执行

父 agent 先用 read_file 或 skill_view 获取完整 SKILL.md，作为 context 参数传给 delegate_task，goal 中要求子 agent 把提供的 SKILL.md 当作 skill 使用。

### 方案 B：子 agent 直接读文件系统

当子 agent 有 terminal + file toolsets 时，可直接 read_file(skill_path) 获取内容。

## 评分格式要求

将 SKILL.md 放入子 agent context 后，评分质量可靠。建议 goal 中附带评分模板：

```
对每个 prompt 输出：
1. 执行思路（按 skill 指引）
2. 最终输出结果
3. 质量评分 1-10
最后给综合实测评分 1-10。
```

## 坑位

| 坑 | 症状 | 修复 |
|----|------|------|
| 子 agent 无法 skill_view() | 报错或忽略 skill | 父 agent 用 read_file 获取内容后作为 context 传入 |
| 子 agent 评分与父 agent 不一致 | 同一 9 维评分差 5-10 分 | 子 agent 更适合只评 dim8（实测），结构维度由父 agent 自己打 |
| 子 agent 跑 dry_run 而非 full_test | 分数不可信 | goal 中显式要求 terminal 执行真实命令验证 |
| 多 skill 跑超时 | delegate_task 137s+ 卡住 | 每个子 agent 只评一个 skill 的 dim8，不评全部 9 维 |
