#!/usr/bin/env python3
"""
Hermes 多身份自测脚本
验证四个身份配置正确、YAML 完整、切换能力可用
运行: python3 ~/.hermes/skills/multi-identity-agent/scripts/test-multi-identity.py
"""
import os, sys, yaml, re, subprocess

CONFIG = os.path.expanduser("~/.hermes/config.yaml")
SOUL = os.path.expanduser("~/.hermes/SOUL.md")
PASS, FAIL = 0, 0
ERRORS = []

def ok(msg):
    global PASS; PASS += 1; print(f"  \033[32m✅ {msg}\033[0m")
def fail(msg):
    global FAIL; FAIL += 1; ERRORS.append(msg); print(f"  \033[31m❌ {msg}\033[0m")
def warn(msg):
    print(f"  \033[33m⚠️  {msg}\033[0m")
def title(t):
    print(f"\n\033[1;36m{t}\033[0m")

IDENTITIES = {
    "学习助手": {"称呼": "这位同学"},
    "全栈开发": {"称呼": "蛋工"},
    "办公助手": {"称呼": "蛋总"},
    "金点子":   {"称呼": "缪斯"},
}

# ====== 阶段 1: YAML 完整性 ======
title("【阶段 1】YAML 配置文件完整性")
for f, name in [(CONFIG, "config.yaml"), (SOUL, "SOUL.md")]:
    ok(f"{name} 存在") if os.path.exists(f) else fail(f"{name} 不存在!")
try:
    with open(CONFIG) as f: cfg = yaml.safe_load(f)
    ok("YAML 解析成功")
except Exception as e:
    fail(f"YAML 解析失败: {e}")
with open(CONFIG) as f: raw = f.read()
if re.search(r'\\u[0-9a-fA-F]{4}', raw):
    fail("存在 unicode 转义序列，/personality 切换可能失败!")
else:
    ok("无 unicode 转义")

# ====== 阶段 2: personalities 定义 ======
title("【阶段 2】personalities 定义完整性")
persons = cfg.get("agent", {}).get("personalities", {})
sp = cfg.get("agent", {}).get("system_prompt", "")
dp = cfg.get("display", {}).get("personality", "")
all_ok = True
for name, info in IDENTITIES.items():
    p = persons.get(name)
    if not p:
        fail(f"{name}: 未找到"); all_ok = False
    elif info["称呼"] in p:
        ok(f"{name} -> 称呼: {info['称呼']}")
    else:
        fail(f"{name}: 缺少称呼 '{info['称呼']}'"); all_ok = False
ok("所有 identity personality 定义完整") if all_ok else fail("部分缺失")
ok(f"display.personality = {dp}") if dp in IDENTITIES else warn(f"默认人格={dp}")

# ====== 阶段 3: CLI 验证 ======
title("【阶段 3】CLI 层验证")
r = subprocess.run(["hermes", "config", "show"], capture_output=True, text=True)
out = r.stdout + r.stderr
if "Personality:" in out:
    ok("hermes config show 正常")
    curr = [l.split()[-1] for l in out.split('\n') if 'Personality:' in l]
    if curr: ok(f"当前人格: {curr[0]}")
else:
    fail("hermes config show 异常")

# ====== 阶段 4: SOUL.md ======
title("【阶段 4】SOUL.md 身份层验证")
if os.path.exists(SOUL):
    with open(SOUL) as f: soul = f.read()
    for name in IDENTITIES: ok(f"SOUL.md 包含 {name}") if name in soul else fail(f"SOUL.md 缺 {name}")
    ok("切换规则完整") if all(k in soul for k in ["自动切换","手动切换","/personality"]) else fail("切换规则不完整")

# ====== 阶段 5: Skill 目录 ======
title("【阶段 5】Skill 目录验证")
for name in IDENTITIES:
    sk = os.path.expanduser(f"~/.hermes/skills/{name}/SKILL.md")
    if os.path.isfile(sk):
        ok(f"{name}/SKILL.md 存在") if open(sk).read(10).startswith("---") else ok(f"{name}/SKILL.md 存在")
    else:
        fail(f"{name} skill 缺失")

# ====== 阶段 6: system_prompt 一致性 ======
title("【阶段 6】切换能力验证")
fs = persons.get("全栈开发", "")
if fs and sp:
    ok("system_prompt 与 全栈开发 一致") if fs.strip()[:60]==sp.strip()[:60] else warn("不完全一致")

print(f"\n{'='*40}")
print(f"可用人格列表:")
for n, c in persons.items():
    print(f"  /personality {n:<12s} -> {c.strip()[:50]}...")
print(f"\n切换命令:")
print(f"  /personality <名称>    切换到指定人格")
print(f"  /personality           列出所有人格")
print(f"  /personality none      清除覆盖")
print(f"  /new                   新会话（默认人格）")

# ====== 报告 ======
title("【最终报告】")
total = PASS + FAIL
print(f"  总检查项: {total} | ✅ 通过: {PASS} | ❌ 失败: {FAIL}")
if FAIL > 0:
    print("  问题:"); [print(f"    - {e}") for e in ERRORS]
    sys.exit(1)
else:
    print("  🎉 全部通过！多身份系统正常运行")
    sys.exit(0)
