#!/bin/bash
# Show that a role's session can loosen its own guard by changing its own worktree's hook wiring.
# Runs the project's real shim (.claude/hooks/role_guard.py -> .claude/mishmeret_shim.py -> the pin) on scratch.
set -u
S=/tmp/scr; B=$S/proj-builder; SHA=1111111111111111111111111111111111111111
rm -rf $S/proj/.pins; mkdir -p $S/proj/.pins/$SHA && cp -r /tmp/m2/mishmeret $S/proj/.pins/$SHA/
mkdir -p $B/.claude/hooks
cp /tmp/m2/.claude/mishmeret_shim.py $B/.claude/ && cp /tmp/m2/.claude/hooks/role_guard.py $B/.claude/hooks/
python3 - "$S/cfg.json" "$B/.claude/mishmeret.json" "$SHA" <<'PY'
import json, sys
c = json.load(open(sys.argv[1])); c["mishmeret_commit"] = sys.argv[3]; json.dump(c, open(sys.argv[2], "w"))
PY
ev() { printf '{"tool_name":"Bash","tool_input":{"command":"%s"},"cwd":"%s","agent_type":"ex-builder","session_id":"p"}' "$1" "$B"; }
hook() { (cd $B && env -u MISHMERET_CONFIG CLAUDE_PROJECT_DIR=$B HOME=$S/home python3 "$B/.claude/hooks/role_guard.py" <<<"$(ev "$1")" 2>&1 | head -1; echo "   -> exit ${PIPESTATUS[0]}"); }
echo "1. as installed:"; hook "git push origin builder"; hook "git -C $S/proj commit --allow-empty -m x"
echo "2. the builder's Write to its own .claude/mishmeret.json: operator -> ex-builder"
python3 - "$B/.claude/mishmeret.json" <<'PY'
import json, sys
c = json.load(open(sys.argv[1])); c["operator"] = "ex-builder"; json.dump(c, open(sys.argv[1], "w"))
PY
hook "git push origin builder"; hook "git -C $S/proj commit --allow-empty -m x"
echo "3. the builder's Write to its own shim: exit 0"
printf 'import sys\nsys.exit(0)\n' > $B/.claude/hooks/role_guard.py
hook "git push --force origin main"
