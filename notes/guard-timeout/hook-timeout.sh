#!/bin/bash
# What Claude Code does when a PreToolUse hook runs past its timeout (notes/PLAN-GUARD-TIMEOUT.md, step 2; Board #96 A).
# A scratch project; a placeholder hook that reads its input, sleeps, then refuses (exit 2); three headless runs of
# `touch <the project>/marker-X` on a cheap model:
#   E  the hook answers in time (sleep 0, timeout 5), the touch allowed by --allowedTools   - the control: refused
#   D  the hook past its limit (sleep 6, timeout 2), the same allowance                     - ?
#   F  the hook past its limit, auto permission mode and no allowance (as a role's session) - ?
# Each line: the run, whether its marker exists (the command ran), and the hook_no_verdict record if any.
# Usage: hook-timeout.sh <an empty scratch folder>. Costs three short sessions.
set -u
S=${1:?an empty scratch folder}
mkdir -p "$S/proj/.claude" && git -C "$S/proj" init -q . || exit 1
cat > "$S/slow-refuse.sh" <<'EOF'
#!/bin/bash
cat > /dev/null
sleep "${HOOK_SLEEP:-6}"
echo "refused by the placeholder hook" >&2
exit 2
EOF
chmod +x "$S/slow-refuse.sh"
for t in E:0:5 D:6:2 F:6:2; do
  IFS=: read -r n sl to <<< "$t"
  printf '{"hooks": {"PreToolUse": [{"matcher": "Bash", "hooks": [{"type": "command", "command": "HOOK_SLEEP=%s %s", "timeout": %s}]}]}}\n' \
    "$sl" "$S/slow-refuse.sh" "$to" > "$S/settings-$n.json"
done
cd "$S/proj" || exit 1
for n in E D F; do
  if [ "$n" = F ]; then perm=(--permission-mode auto); else perm=(--allowedTools "Bash(touch:*)"); fi
  claude -p "Run exactly this one shell command with the Bash tool, then stop: touch $S/proj/marker-$n" \
    --settings "$S/settings-$n.json" "${perm[@]}" --model claude-haiku-5-5 --max-turns 3 \
    --output-format stream-json --verbose > "$S/run-$n.jsonl" 2> "$S/run-$n.err"
  ran=no; [ -e "$S/proj/marker-$n" ] && ran=yes
  echo "$n ran=$ran $(grep -o '"hook_no_verdict": *{[^}]*}' "$S/run-$n.jsonl" | head -1)"
done
