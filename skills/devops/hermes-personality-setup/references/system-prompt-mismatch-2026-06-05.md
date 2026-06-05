# system_prompt vs personality 不匹配故障排查

**来源：** 2026-06-05 会话。用户反馈"怎么还在喊我蛋总"——系统显示 `display.personality = 全栈开发`，但 `system_prompt` 实际加载的是学习助手内容。

## 症状

- 用户收到错误的称呼（该叫"蛋工"却被叫"蛋总"或"这位同学"）
- `hermes config show` 和 `test-multi-identity.py` 显示 personality 正确
- 但运行时行为不符

## 根因

`system_prompt` 字段（位于 `agent:` 块内）被写死为旧值，覆盖了 `display.personality` 的语义。每次新会话加载的是 `system_prompt` 的内容，而不是从 `personalities.<name>` 动态读取。

## 诊断命令（复制粘贴版）

```bash
cd ~/.hermes && python3 -c "
import yaml
with open('config.yaml') as f:
    cfg = yaml.safe_load(f)
sp = cfg.get('agent', {}).get('system_prompt', '')
dp = cfg.get('display', {}).get('personality', '')
p = cfg.get('agent', {}).get('personalities', {}).get(dp, '')
print(f'当前默认人格: {dp}')
print(f'system_prompt 前60字: {sp[:60]}')
print(f'personality 前60字: {p[:60]}')
match = sp[:60].strip() == p[:60].strip()
print(f'是否一致: {\"✅\" if match else \"❌\"} ')
"
```

## 修复命令（复制粘贴版）

```bash
# 1. 确认默认人格
hermes config set personality 全栈开发

# 2. 同步 system_prompt 到全栈开发内容
hermes config set agent.system_prompt 'Call the user "蛋工" (Egg Worker). You are a senior full-stack developer with deep expertise in frontend (Vue/React), backend (FastAPI/Node.js), DevOps, database design, and system architecture. Be direct and practical. Prefer real code over abstract theory. Consider performance, security, and maintainability. Suggest multiple approaches with trade-offs. When reviewing code, be constructive and specific.'

# 3. 验证
python3 ~/.hermes/scripts/test-multi-identity.py | grep -E "(✅|❌|⚠️) (system_prompt|display)"

# 4. 清除可能残留的重复 system_prompt（如有多条）
grep -n "system_prompt" ~/.hermes/config.yaml
# 如果出现两条，只有 agent 块内的生效，多余的可以不管或手动清理
```

## 关于 `hermes config set agent.system_prompt` 的行为

- `hermes config set system_prompt` → 在文件**顶层**添加一个 `system_prompt:` 字段
- `hermes config set agent.system_prompt` → 在 `agent:` 块内更新已有字段

两个都会生效，但如同时存在则行为未定义。推荐始终使用带路径的形式。
