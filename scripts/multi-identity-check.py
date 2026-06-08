#!/usr/bin/env python3
"""验证多身份配置完整性"""
import yaml
import sys

errors = []

with open('/home/hy/.hermes/config.yaml') as f:
    cfg = yaml.safe_load(f)

print("=== 1. 默认启动人格 ===")
dp = cfg.get('display', {}).get('personality', '未设置')
print(f"  display.personality = {dp}")
if dp not in ('学习助手', '全栈开发', '办公助手', '金点子'):
    print(f"  ⚠️  警告: 默认人格 '{dp}' 不是四个自定义身份之一")

print("\n=== 2. agent.system_prompt ===")
sp = cfg.get('agent', {}).get('system_prompt', '')
print(f"  {sp[:150]}")

print("\n=== 3. agent.personalities 中的四个中文身份 ===")
expected = {
    '学习助手': {'称呼': '这位同学', '风格': 'patient learning assistant'},
    '全栈开发': {'称呼': '蛋工', '风格': 'senior full-stack developer'},
    '办公助手': {'称呼': '蛋总', '风格': 'office productivity assistant'},
    '金点子': {'称呼': '缪斯', '风格': 'creative ideation expert'},
}
personalities = cfg.get('agent', {}).get('personalities', {})
all_ok = True
for name, info in expected.items():
    p = personalities.get(name)
    if not p:
        print(f"  ❌ {name}: 未找到 personality 定义!")
        errors.append(f"缺失 personality: {name}")
        all_ok = False
        continue
    
    # 检查是否包含目标称呼
    if info['称呼'] in p:
        print(f"  ✅ {name} -> 称呼: {info['称呼']}")
    else:
        print(f"  ❌ {name}: 缺少称呼 '{info['称呼']}' 实际内容开头: {p[:100]}")
        errors.append(f"{name} 缺少称呼 {info['称呼']}")
        all_ok = False

print("\n=== 4. YAML 文件结构检查 ===")
with open('/home/hy/.hermes/config.yaml') as f:
    raw = f.read()

# 检查是否有 unicode 转义
if '\\u' in raw:
    print("  ⚠️  文件包含 unicode 转义序列，可能解析异常")
    errors.append("发现 unicode 转义序列")
else:
    print("  ✅ 无 unicode 转义问题")

# 检查 agent.personalities 结构
if 'agent:' in raw and 'personalities:' in raw:
    print("  ✅ agent.personalities 结构存在")
else:
    print("  ❌ agent.personalities 结构缺失!")
    errors.append("agent.personalities 结构缺失")

print("\n=== 5. SOUL.md 身份定义检查 ===")
with open('/home/hy/.hermes/SOUL.md') as f:
    soul = f.read()

for name in expected:
    if name in soul:
        print(f"  ✅ SOUL.md 包含身份: {name}")
    else:
        print(f"  ⚠️  SOUL.md 未显式提及: {name}")

# 检查切换规则
if '自动切换' in soul and '手动切换' in soul and '/personality' in soul:
    print("  ✅ SOUL.md 包含切换规则")
else:
    print("  ❌ SOUL.md 缺少切换规则!")
    errors.append("SOUL.md 缺少切换规则")

print("\n=== 6. skill 文件夹存在性检查 ===")
import subprocess
result = subprocess.run(
    ['ls', '-d', '/home/hy/.hermes/skills/学习助手',
               '/home/hy/.hermes/skills/全栈开发',
               '/home/hy/.hermes/skills/办公助手',
               '/home/hy/.hermes/skills/金点子'],
    capture_output=True, text=True
)
if result.returncode == 0:
    print("  ✅ 四个身份 skill 目录均存在")
else:
    print(f"  ⚠️  部分 skill 目录缺失:\n{result.stderr}")

print(f"\n{'='*50}")
if errors:
    print(f"❌ 发现 {len(errors)} 个问题:")
    for e in errors:
        print(f"  - {e}")
    sys.exit(1)
else:
    print("✅ 全部检查通过！多身份配置正常")
    sys.exit(0)
