#!/bin/bash
# cursor-config → Hermes Skills Sync (symlink mode)
set -e

CURSOR_DIR="$HOME/cursor-config"
CC_SWITCH="$HOME/.cc-switch/skills"
HERMES_SKILLS="$HOME/.hermes/skills"
SYNC_LOG="$HOME/.hermes/logs/cursor-sync.log"
TIMESTAMP=$(date '+%Y-%m-%d %H:%M:%S')

mkdir -p "$(dirname "$SYNC_LOG")"

# Step 1: Get skill list from DB
SKILL_MAP=$(cd ~/.cc-switch && python3 -c "
import sqlite3
conn = sqlite3.connect('cc-switch.db')
cur = conn.cursor()
cur.execute(\"SELECT directory FROM skills WHERE repo_owner='deosiree' AND repo_name='cursor-config'\")
for r in cur.fetchall():
    print(r[0])
conn.close()
" 2>/dev/null)

[ -z "$SKILL_MAP" ] && { echo "[$TIMESTAMP] WARN: No skills found in DB" >> "$SYNC_LOG"; exit 1; }

# Step 2: Try to pull/update repo (timeout-guarded)
HAVE_REPO=false
if [ -d "$CURSOR_DIR" ]; then
    if [ -d "$CURSOR_DIR/.git" ]; then
        cd "$CURSOR_DIR" && git pull 2>/dev/null && HAVE_REPO=true
    fi
else
    # Try clone with timeout via background
    git clone --depth 1 git@github.com:deosiree/cursor-config.git "$CURSOR_DIR" > /dev/null 2>&1 &
    CLONE_PID=$!
    (sleep 20 && kill $CLONE_PID 2>/dev/null) &
    TIMER_PID=$!
    wait $CLONE_PID 2>/dev/null && HAVE_REPO=true
    kill $TIMER_PID 2>/dev/null
fi

# Step 3: Determine source
if $HAVE_REPO; then
    echo "[$TIMESTAMP] ✅ 源: cursor-config 仓库 ($CURSOR_DIR)" >> "$SYNC_LOG"
else
    echo "[$TIMESTAMP] ℹ️ 源: cc-switch 缓存（仓库不可达，停留在上次版本）" >> "$SYNC_LOG"
fi

# Step 4: Create symlinks
SYNCED=0
echo "$SKILL_MAP" | while read skill_dir; do
    [ -z "$skill_dir" ] && continue

    # Find source
    src=""
    if $HAVE_REPO; then
        src=$(find "$CURSOR_DIR" -maxdepth 3 -type d -name "$skill_dir" 2>/dev/null | head -1)
    fi
    [ -z "$src" ] && src="$CC_SWITCH/$skill_dir"
    [ ! -d "$src" ] && { echo "[$TIMESTAMP] ⚠ SRC MISSING: $skill_dir" >> "$SYNC_LOG"; continue; }

    dest="$HERMES_SKILLS/$skill_dir"
    # Skip real directories (custom skills that are NOT symlinks)
    [ -d "$dest" ] && [ ! -L "$dest" ] && { echo "[$TIMESTAMP] ⏭ CUSTOM SKIP: $skill_dir" >> "$SYNC_LOG"; continue; }

    [ -e "$dest" ] && rm -rf "$dest"
    ln -sfn "$src" "$dest"
    echo "[$TIMESTAMP] 🔗 $skill_dir" >> "$SYNC_LOG"
    ((SYNCED++))
done

echo "[$TIMESTAMP] ✅ 同步完成 ($SYNCED skills)" >> "$SYNC_LOG"
