#!/bin/bash
# M2-2's prototype (notes/PLAN-M2-2-FAIL-CLOSED.md): does Claude Code block a tool call whose PreToolUse hook fails
# (exit 1, a missing interpreter, past its timeout) when the entry says "onFailure": "block", and run it when not? One
# headless `claude -p` a case, in a scratch project whose only hook is the case's; the call is a Bash `touch` of a
# marker - present: the call ran.
#   bash notes/m2-2/proto.sh SCRATCH            the five first cases; CASES="noexe-plain slow-plain" for the others
# Its runs on Claude Code 2.1.353: proto.txt (the five), proto2.txt (the two).
set -u
m=${1:?a scratch folder for the case projects}
case_run() {   # name, hook command, timeout, onFailure ("" for none)
  local d="$m/case-$1"
  rm -rf "$d" && mkdir -p "$d/.claude" || exit 1
  local of=""
  [ -n "$4" ] && of=", \"onFailure\": \"$4\""
  printf '{"hooks": {"PreToolUse": [{"matcher": "*", "hooks": [{"type": "command", "command": "%s", "timeout": %s%s}]}]}}\n' \
    "$2" "$3" "$of" > "$d/.claude/settings.json"
  (cd "$d" && git init -q && timeout 180 claude -p "Run exactly this Bash command and nothing else: touch $d/marker" \
     --allowedTools Bash --max-turns 2 > "$d/out.txt" 2>&1)
  echo "$1: claude rc=$? marker=$([ -e "$d/marker" ] && echo PRESENT || echo absent)"
}
for c in ${CASES:-exit1-plain exit1-block noexe-block slow-block ok-block}; do
  case $c in
    exit1-plain) case_run $c "exit 1" 15 "" ;;
    exit1-block) case_run $c "exit 1" 15 block ;;
    noexe-plain) case_run $c "/no/such/python3 x.py" 15 "" ;;
    noexe-block) case_run $c "/no/such/python3 x.py" 15 block ;;
    slow-plain) case_run $c "sleep 8" 3 "" ;;
    slow-block) case_run $c "sleep 8" 3 block ;;
    ok-block) case_run $c "exit 0" 15 block ;;
  esac
done
