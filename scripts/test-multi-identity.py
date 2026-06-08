#!/usr/bin/env python3
"""
Hermes 多身份自测脚本
验证四个身份配置正确，可正常切换
运行: python3 /home/hy/.hermes/scripts/test-multi-identity.py
"""
import os, sys, yaml, re

CONFIG = "/home/hy/.hermes/config.yaml"
SOUL = "/home/hy/.hermes/SOUL.md"

PASS = 0
FAIL = 0
ERRORS = []

def ok(msg):
    global PASS
    PASS += 1
    print(f"  \033[32m✅ {msg}\033[0m")

def fail(msg):
    global FAIL
    FAIL += 1
    ERRORS.append(msg)
    print(f"  \033[31m❌ {msg}\033[0m")

def warn(msg):
    print(f"  \033[33m⚠️  {msg}\033[0m")

def title(t):
    print(f"\n\033[1;36m{t}\033[0m")

IDENTITIES = {
    "学习助手": {"称呼": "这位同学", "简介": "patient, knowledgeable learning assistant"},
    "全栈开发": {"称呼": "蛋工",     "简介": "senior full-stack developer"},
    "办公助手": {"称呼": "蛋总",     "简介": "office productivity assistant"},
    "金点子":   {"称呼": "缪斯",     "简介": "creative ideation expert"},
}

# ============================================================
title("【阶段 1】YAML 配置文件完整性")
# ============================================================

if os.path.exists(CONFIG):
    ok("config.yaml 存在")
else:
    fail("config.yaml 不存在!")

if os.path.exists(SOUL):
    ok("SOUL.md 存在")
else:
    fail("SOUL.md 不存在!")

try:
    with open(CONFIG) as f:
        cfg = yaml.safe_load(f)
    ok("YAML 解析成功")
except Exception as e:
    fail(f"YAML 解析失败: {e}")

with open(CONFIG) as f:
    raw = f.read()
if re.search(r'\\u[0-9a-fA-F]{4}', raw):
    fail("存在 unicode 转义序列（如 \\u5168...），可能切换失败!")
else:
    ok("无 unicode 转义问题")

# ============================================================
title("【阶段 2】personalities 定义完整性")
# ============================================================

persons = cfg.get("agent", {}).get("personalities", {})
system_prompt = cfg.get("agent", {}).get("system_prompt", "")
dp = cfg.get("display", {}).get("personality", "")

all_personality_ok = True
for name, info in IDENTITIES.items():
    p = persons.get(name)
    if not p:
        fail(f"{name}: 未找到 personality 定义")
        all_personality_ok = False
        continue
    if info["称呼"] in p:
        ok(f"{name} -> 称呼: {info['称呼']}")
    else:
        fail(f"{name}: 缺少称呼 '{info['称呼']}'，实际开头: {p[:80]}")
        all_personality_ok = False

if dp in IDENTITIES:
    ok(f"display.personality = {dp}（默认启动人格）")
else:
    warn(f"display.personality = {dp}（非四个自定义身份之一）")

if all_personality_ok:
    ok("所有 identity personality 定义完整")
else:
    fail("部分 personality 定义不完整")

# ============================================================
title("【阶段 3】CLI 层验证")
# ============================================================

import subprocess
r = subprocess.run(["hermes", "config", "show"], capture_output=True, text=True)
out = r.stdout + r.stderr
if "Personality:" in out:
    ok("hermes config show 工作正常")
    curr = [l.split()[-1] for l in out.split('\n') if 'Personality:' in l]
    if curr:
        ok(f"当前人格: {curr[0]}")
else:
    fail("hermes config show 异常")
    warn(f"输出: {out[:200]}")

# ============================================================
title("【阶段 4】SOUL.md 身份层验证")
# ============================================================

if os.path.exists(SOUL):
    with open(SOUL) as f:
        soul = f.read()
    for name in IDENTITIES:
        if name in soul:
            ok(f"SOUL.md 包含身份: {name}")
        else:
            fail(f"SOUL.md 缺少身份: {name}")
    
    if "自动切换" in soul and "手动切换" in soul and "/personality" in soul:
        ok("SOUL.md 切换规则完整")
    else:
        fail("SOUL.md 切换规则不完整")
else:
    fail("SOUL.md 不存在，跳过阶段4")

# ============================================================
title("【阶段 5】Skill 目录验证")
# ============================================================

for name in IDENTITIES:
    skill_dir = os.path.expanduser(f"~/.hermes/skills/{name}")
    skill_file = os.path.join(skill_dir, "SKILL.md")
    if os.path.isdir(skill_dir) and os.path.isfile(skill_file):
        with open(skill_file) as f:
            first = f.read(200)
        if first.startswith("---"):
            ok(f"{name}/SKILL.md 存在且格式正确")
        else:
            ok(f"{name}/SKILL.md 存在")
    else:
        fail(f"{name} skill 目录缺失")
        if os.path.isdir(skill_dir):
            warn(f"  {skill_dir} 存在但没有 SKILL.md")

# ============================================================
title("【阶段 6】切换能力验证")
# ============================================================

# 验证 system_prompt 与 全栈开发 一致（确保默认身份和身份定义匹配）
fs_personality = persons.get("全栈开发", "")
if fs_personality and system_prompt:
    # 提取关键短语比较
    fs_key = fs_personality.replace('Call the user "蛋工"', '').strip()[:60]
    sys_key = system_prompt.replace('Call the user "蛋工"', '').strip()[:60]
    if fs_key == sys_key:
        ok("system_prompt 与 全栈开发 personality 一致")
    else:
        warn("system_prompt 与 全栈开发 personality 不完全一致")
        warn(f"  system_prompt: {sys_key}")
        warn(f"  personality:   {fs_key}")

# 列出可用人格
print()
print("=" * 50)
print("可用人格列表:")
print("=" * 50)
for name, content in persons.items():
    preview = content.strip()[:60].replace('\n', ' ')
    print(f"  /personality {name:<12s} -> {preview}...")
print()

print("切换方式:")
print("  /personality             列出所有人格")
print("  /personality 学习助手    切换到学习助手")
print("  /personality 全栈开发    切换到全栈开发")
print("  /personality 办公助手    切换到办公助手")
print("  /personality 金点子      切换到金点子")
print("  /personality none        清除人格覆盖")
print("  /new                     新会话（默认回到 display.personality）")

# ============================================================
title("【最终报告】")
# ============================================================

TOTAL = PASS + FAIL
print(f"\n  总检查项: {TOTAL}")
print(f"  ✅ 通过:  {PASS}")
print(f"  ❌ 失败:  {FAIL}")
print()

if FAIL > 0:
    print("  问题列表:")
    for e in ERRORS:
        print(f"    - {e}")
    print()
    print(f"  ❌ 多身份系统有 {FAIL} 个问题需要修复!")
    sys.exit(1)
else:
    print("  🎉 全部通过！多身份系统正常运行")
    print()
    print("  📝 使用方式:")
    print("     在对话中发送 /personality <身份名> 即可切换")
    print("     例如: /personality 学习助手")
    print("           /personality 全栈开发")
    print("           /personality 办公助手")
    print("           /personality 金点子")
    sys.exit(0)
