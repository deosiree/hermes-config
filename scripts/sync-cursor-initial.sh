#!/bin/bash
# 首次同步：从 cc-switch 已有的 cursor-config skill 复制到 Hermes
# 这些文件已经在 cc-switch 更新到最新，直接复制

CC_SKILLS="$HOME/.cc-switch/skills"
HERMES_SKILLS="$HOME/.hermes/skills"

echo "=== 从 cc-switch 同步 cursor-config skills 到 Hermes ==="
SYNCED=0

cd ~/.cc-switch && python3 -c "
import sqlite3
conn = sqlite3.connect('cc-switch.db')
cur = conn.cursor()
cur.execute(\"SELECT directory FROM skills WHERE repo_owner='deosiree' AND repo_name='cursor-config'\")
for r in cur.fetchall():
    print(r[0])
conn.close()
" 2>/dev/null | while read dir; do
    src="$CC_SKILLS/$dir"
    dest="$HERMES_SKILLS/$dir"
    
    if [ ! -d "$src" ]; then
        echo "⚠ SRC MISSING: $dir"
        continue
    fi
    
    # 如果目标已存在且是自己创建的（不是 symlink），跳过
    if [ -d "$dest" ] && [ ! -L "$dest" ] && [ -f "$dest/SKILL.md" ]; then
        echo "⏭ EXISTS: $dir"
        continue
    fi
    
    # 创建/更新
    mkdir -p "$(dirname "$dest")"
    rsync -a --delete "$src/" "$dest/" 2>/dev/null
    echo "✅ SYNC: $dir"
    SYNCED=$((SYNCED + 1))
done

echo ""
echo "完成"