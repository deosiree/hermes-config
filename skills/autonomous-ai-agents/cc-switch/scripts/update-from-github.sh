#!/bin/bash
# =============================================================================
# cc-switch: Update All Skills from GitHub Source Repos
# =============================================================================
# Clones/pulls all 15 source repos and syncs updated skill files into
# ~/.cc-switch/skills/<directory>/
#
# Usage:
#   bash scripts/update-from-github.sh [--dry-run]
#
# Options:
#   --dry-run  Show what would be done without copying files
#
# Requires: git, rsync, python3 (with sqlite3 module)
# =============================================================================

set -euo pipefail

DRY_RUN=false
[[ "${1:-}" == "--dry-run" ]] && DRY_RUN=true

CC_SKILLS="$HOME/.cc-switch/skills"
CLONE_DIR="$(mktemp -d /tmp/cc-switch-update-XXXXX)"
CHANGED=0
TOTAL=0
ERRORS=0

cleanup() { rm -rf "$CLONE_DIR"; }
trap cleanup EXIT

log()   { echo "  $*"; }
ok()    { TOTAL=$((TOTAL + 1)); CHANGED=$((CHANGED + 1)); echo "  ✅ $1"; }
skip()  { TOTAL=$((TOTAL + 1)); echo "  ⚠ $1"; }
fail()  { TOTAL=$((TOTAL + 1)); ERRORS=$((ERRORS + 1)); echo "  ❌ $1"; }

sync_skill() {
    local src="$1" dest_name="$2"
    [[ ! -d "$src" ]] && { skip "SRC MISSING: $dest_name"; return; }
    local dest="$CC_SKILLS/$dest_name"
    [[ ! -d "$dest" ]] && { skip "DEST MISSING (not in cc-switch): $dest_name"; return; }
    if $DRY_RUN; then
        echo "  📋 WOULD SYNC: $dest_name ← $src"
        return
    fi
    rsync -a --delete --exclude='.git' "$src/" "$dest/" 2>/dev/null && ok "$dest_name" || fail "$dest_name"
}

clone_or_pull() {
    local owner="$1" name="$2" branch="$3" dest="$4"
    local branch_arg="$branch"
    [[ "$branch" == "HEAD" ]] && branch_arg="main"
    if [[ -d "$dest/.git" ]]; then
        log "Pulling $owner/$name ..."
        git -C "$dest" pull --ff-only 2>/dev/null | tail -1
    else
        log "Cloning $owner/$name ..."
        git clone --depth 1 --branch "$branch_arg" "https://github.com/$owner/$name.git" "$dest" 2>&1 | tail -1
    fi
}

echo "🔄 cc-switch: Updating skills from GitHub source repos"
echo ""

# =============================================================================
# STEP 1: Clone / pull all source repos
# =============================================================================
echo "═══ Step 1: Fetch source repos ═══"

clone_or_pull ComposioHQ     awesome-claude-skills            master  "$CLONE_DIR/awesome-claude-skills"
clone_or_pull JimLiu         baoyu-skills                     main    "$CLONE_DIR/baoyu-skills"
clone_or_pull affaan-m       everything-claude-code           HEAD    "$CLONE_DIR/everything-claude-code"
clone_or_pull alchaincyf     darwin-skill                     master  "$CLONE_DIR/darwin-skill"
clone_or_pull alchaincyf     elon-musk-skill                  HEAD    "$CLONE_DIR/elon-musk-skill"
clone_or_pull alchaincyf     feynman-skill                    HEAD    "$CLONE_DIR/feynman-skill"
clone_or_pull anthropics     skills                           main    "$CLONE_DIR/anthropics-skills"
clone_or_pull cexll          myclaude                         master  "$CLONE_DIR/myclaude"
clone_or_pull deosiree       copilot-custom-prompts            main    "$CLONE_DIR/copilot-custom-prompts"
clone_or_pull deosiree       copilot-custom-prompts-skills     main    "$CLONE_DIR/copilot-custom-prompts-skills"
clone_or_pull deosiree       cursor-config                    main    "$CLONE_DIR/cursor-config"
clone_or_pull jackwener      OpenCLI                          main    "$CLONE_DIR/OpenCLI"
clone_or_pull nicobailon     visual-explainer                 main    "$CLONE_DIR/visual-explainer"
clone_or_pull obra           superpowers                      HEAD    "$CLONE_DIR/superpowers"
clone_or_pull vercel-labs    skills                           HEAD    "$CLONE_DIR/vercel-labs-skills"

echo ""

# =============================================================================
# STEP 2: Query skill-to-repo mapping from cc-switch.db
# =============================================================================
echo "═══ Step 2: Sync skill files ═══"

# Build a lookup from (owner, repo) → clone directory path
declare -A REPO_DIR
REPO_DIR["affaan-m/everything-claude-code"]="$CLONE_DIR/everything-claude-code"
REPO_DIR["deosiree/cursor-config"]="$CLONE_DIR/cursor-config"
REPO_DIR["deosiree/copilot-custom-prompts-skills"]="$CLONE_DIR/copilot-custom-prompts-skills"
REPO_DIR["deosiree/copilot-custom-prompts"]="$CLONE_DIR/copilot-custom-prompts"
REPO_DIR["jackwener/OpenCLI"]="$CLONE_DIR/OpenCLI"
REPO_DIR["obra/superpowers"]="$CLONE_DIR/superpowers"
REPO_DIR["alchaincyf/darwin-skill"]="$CLONE_DIR/darwin-skill"
REPO_DIR["alchaincyf/elon-musk-skill"]="$CLONE_DIR/elon-musk-skill"
REPO_DIR["alchaincyf/feynman-skill"]="$CLONE_DIR/feynman-skill"
REPO_DIR["nicobailon/visual-explainer"]="$CLONE_DIR/visual-explainer"
REPO_DIR["vercel-labs/skills"]="$CLONE_DIR/vercel-labs-skills"
REPO_DIR["anthropics/skills"]="$CLONE_DIR/anthropics-skills"
REPO_DIR["ComposioHQ/awesome-claude-skills"]="$CLONE_DIR/awesome-claude-skills"
REPO_DIR["JimLiu/baoyu-skills"]="$CLONE_DIR/baoyu-skills"
REPO_DIR["cexll/myclaude"]="$CLONE_DIR/myclaude"

# For cursor-config, try these subdirectories
CURSOR_SUBDIRS=("" "vue-skills/" "dev-skills/" "debug-or-review-skills/" "common-skills/" "system-skills/" "test-skills/" "agent-skills/" "role-skills/" "git-skills/" "md-skills/" "html-skills/" "go-skills/" "nebula-skills/" "frontend-slides/")

python3 << 'PYEOF' | while IFS='|' read -r dir owner repo; do
import sqlite3, os, sys
db = os.path.expanduser("~/.cc-switch/cc-switch.db")
conn = sqlite3.connect(db)
cur = conn.cursor()
cur.execute("SELECT directory, repo_owner, repo_name FROM skills WHERE repo_owner IS NOT NULL AND repo_owner != ''")
for row in cur.fetchall():
    print(f"{row[0]}|{row[1]}|{row[2]}")
conn.close()
PYEOF
    [[ -z "$dir" ]] && continue
    repo_key="$owner/$repo"
    repo_dir="${REPO_DIR[$repo_key]:-}"

    if [[ -z "$repo_dir" ]]; then
        skip "UNKNOWN REPO: $dir ($repo_key)"
        continue
    fi

    src=""
    case "$repo_key" in
        "affaan-m/everything-claude-code")
            src="$repo_dir/skills/$dir"
            ;;
        "jackwener/OpenCLI")
            [[ -d "$repo_dir/$dir" ]]             && src="$repo_dir/$dir"
            [[ -z "$src" && -d "$repo_dir/skills/$dir" ]]  && src="$repo_dir/skills/$dir"
            [[ -z "$src" && -d "$repo_dir/clis/$dir" ]]    && src="$repo_dir/clis/$dir"
            ;;
        "deosiree/cursor-config")
            for sub in "${CURSOR_SUBDIRS[@]}"; do
                candidate="$repo_dir/$sub$dir"
                if [[ -d "$candidate" ]]; then
                    src="$candidate"
                    break
                fi
            done
            ;;
        "deosiree/copilot-custom-prompts-skills")
            src="$repo_dir/$dir"
            ;;
        "obra/superpowers")
            src="$repo_dir/skills/$dir"
            ;;
        "vercel-labs/skills")
            src="$repo_dir/skills/$dir"
            ;;
        "alchaincyf/darwin-skill"|"alchaincyf/elon-musk-skill"|"alchaincyf/feynman-skill"|"nicobailon/visual-explainer")
            src="$repo_dir"
            ;;
        *)
            # Generic: try repo root then repo/skills/
            [[ -d "$repo_dir/$dir" ]]           && src="$repo_dir/$dir"
            [[ -z "$src" && -d "$repo_dir/skills/$dir" ]] && src="$repo_dir/skills/$dir"
            ;;
    esac

    if [[ -n "$src" ]]; then
        sync_skill "$src" "$dir"
    else
        skip "NOT FOUND in $repo_key: $dir"
    fi
done

echo ""
echo "═══ Summary ═══"
echo "  Total: $TOTAL   Synced: $CHANGED   Failed: $ERRORS"
echo ""

if $DRY_RUN; then
    echo "(dry run — no files were copied)"
fi

exit $ERRORS
