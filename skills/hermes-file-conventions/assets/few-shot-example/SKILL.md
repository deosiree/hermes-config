---
name: hermes-file-conventions few-shot 示例
description: 完整展示 hermes-file-conventions 已被加载并正确路由到子 skill 的场景。
---

# 示例：用户询问文件存放位置

## 场景 1：文件放哪

### 用户输入

```
有个新项目 requirements-pool，文件放哪？
```

### 技能执行路径

1. **hermes-file-conventions 被命中**（description 关键词"文件放哪"）
2. → 加载 `intention-skills/分析-文件现状` → 意图明确 → 路由到 `feature-skills/文件路径规范`
3. → 执行规则：`/mnt/c/Documents/Repertory/personal/requirements-pool/`

### 输出

项目应存放在：
```
/mnt/c/Documents/Repertory/personal/requirements-pool/
```
因为：
- 个人项目 → `personal/` 分类
- Windows 文件系统 → 用 `git.exe` 操作

## 场景 2：git clone

### 用户输入

```
克隆 requirements-pool 仓库
```

### 技能执行路径

1. → `intention-skills/路由-文件操作` → 匹配"git clone"
2. → 路由到 `feature-skills/git操作`

### 输出

```bash
cd /mnt/c/Documents/Repertory/personal/
git.exe clone git@github.com:deosiree/requirements-pool.git
cd requirements-pool
pnpm install
```

## 场景 3：规范类skill

### 用户输入

```
规范类skill到底指什么？
```

### 技能执行路径

1. → `intention-skills/路由-文件操作` → 匹配"规范类skill"
2. → 路由到 `feature-skills/设计哲学`

### 输出

SOUL.md 中的"规范类 skill"特指本 skill（hermes-file-conventions），不是 gen-README 或 coding-standards。见 [[feature-skills/设计哲学]] 更多说明。
