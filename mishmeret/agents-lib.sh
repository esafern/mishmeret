# agents-lib.sh - what agents.sh and agents-morning.sh share (the duplication audit's E26; the reviewer, Board #82 A,
# 2026-10-26): the clone they work in, the roles they start, where a session's transcript is, and which tmux pane a
# role's session runs in. Each script kept its own copy; with the clone set, the night run read one clone and its Go
# started the roles, through agents.sh, in another. Sourced by both, never run alone.
#
# All of it is the project's, from its config (mishmeret/config.py --shell): the clone is the config's root, so a
# script one of them starts (agents.sh, from the night run's Go) works in the same clone through MISHMERET_CONFIG.

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
. "$HERE/term.sh"   # every terminal step, tmux's or WezTerm's (notes/PLAN-TERMINAL-ADAPTER.md)
# NO PROJECT NAMED, NO RUN (two runs of 2026-11-05, each this checkout's script run directly): one, in Mishmeret's own
# folder, was refused without saying where to run it from; the other, in the project's folder, ran this checkout - not
# the commit the project pins - and exported the config it read to every role with no shim's mark, so the project's
# shim in a role's worktree kept the main clone's config. A start script runs through the project's own copy (its shim
# names the config and the pinned commit, and marks what it sets) or with MISHMERET_CONFIG set by hand.
[ -n "${MISHMERET_CONFIG:-}" ] || { echo "$(basename "$0"): no project named - run the project's own $(basename "$0") from its folder (bash $(basename "$0") there): it names the project's config and the Mishmeret commit the project pins. Or set MISHMERET_CONFIG to the project's .claude/mishmeret.json." >&2; exit 1; }
MM_CFG=$(python3 "$HERE/config.py" --shell) || { echo "$(basename "$0"): the Mishmeret config $MISHMERET_CONFIG cannot be read" >&2; exit 1; }
eval "$MM_CFG"
DIR="$MM_ROOT"
# THE PROJECT'S PYTHON, OR python3 WHEN ITS CONFIG NAMES NONE (the `python` field is OPTIONAL; these scripts' Python
# needs the standard library alone): with none, every `"$PY" ...` here ran a command named "" - Mishmeret's own watch's
# first pass, 2026-12-01 ("board.py due failed"; the log's M32), and its night run's reads of a role
PY="${MM_PYTHON:-python3}"
ROLES="$MM_ROLES"
SESSION="$MM_SESSION"

# A ROLE RUN BY PI (the config's `runner: pi`; notes/PLAN-PI-FIRST-CLASS.md, item 4; mishmeret-architect's condition 4):
# nothing is typed into its pane and nothing is read off pi's screen. A script asks its guard extension instead, through
# <state_dir>/pi-sessions/<role>.request; the extension takes it only while the session is idle with nothing in its
# editor, and answers once in <role>.answer.<the request's id> - its own file, so two writers never read each other's
# (mishmeret-verifier's LOW 1 on f9ce22e): sent, busy, words (the editor holds text), or stale. The script decides
# what to do with any answer but sent, as it does with words in Claude Code's prompt; nothing is ever held for later.
# A RUNNING SESSION'S RUNNER IS ITS OWN (Board #29 A; notes/PLAN-LIVE-RUNNER.md): a role the config runs by pi is
# Claude Code's while a Claude Code session runs under its name (the config switched under it); absent or unreadable,
# the config's word. A role the config runs by Claude Code is read no further - is_pi runs in loops (any_claude) - so a
# pi session left running after a switch back to Claude Code is not seen.
is_pi() {
  config_pi "$1" || return 1
  [ "$("$PY" "$HERE/role_sessions.py" --runner "$1" 2>/dev/null)" != claude ]
}
# the config's word alone: a START's (agents.sh's start_role) - the role is started by its config's runner, and a
# session under its name running stops it (condition 18), whichever runner that session is
config_pi() { case " $MM_PI_ROLES " in *" $1 "*) return 0 ;; esac; return 1; }
any_claude() {   # success when a role with a pane is run by Claude Code (condition 12: `claude update` only then)
  local r; for r in $ROLES; do is_pi "$r" || return 0; done; return 1
}
PRESENCE="$MM_STATE_DIR/pi-sessions"
pi_ask() {   # role close|command [text] -> prints the answer: sent, busy, words, stale; "?" when none came in 10 s, or
             # its session could not be read; "held" when another request stood for 10 s
  local req="$PRESENCE/$1.request" ans sid id n a
  sid=$(role_info "$1" | cut -d' ' -f2)
  [ -n "$sid" ] && [ "$sid" != "-" ] || { echo "?"; return; }
  id="$$.$RANDOM.$(date +%s)"; ans="$PRESENCE/$1.answer.$id"
  mkdir -p "$PRESENCE"
  # ONE REQUEST AT A TIME (mishmeret-verifier's LOW 1 on the plan: the watch's ring and --next's close may meet): created
  # exclusively (noclobber), so a second writer waits for the first to be answered and never replaces it
  n=0
  until ( set -C; "$PY" -c 'import json, sys; print(json.dumps(dict(zip(("id", "session", "kind", "text"), sys.argv[1:]))))' \
            "$id" "$sid" "$2" "${3:-}" > "$req" ) 2>/dev/null; do
    n=$((n + 1)); [ "$n" -le 20 ] || { echo held; return; }
    sleep 0.5
  done
  n=0
  while [ "$n" -lt 20 ]; do
    a=$("$PY" -c 'import json, sys
d = json.load(open(sys.argv[1]))
print(d.get("answer", "") if d.get("id") == sys.argv[2] else "")' "$ans" "$id" 2>/dev/null)
    if [ -n "$a" ]; then rm -f "$ans"; echo "$a"; return; fi
    n=$((n + 1)); sleep 0.5
  done
  # no answer: its request is taken back (if still its own), so it is never acted on later
  "$PY" -c 'import json, os, sys
try:
    if json.load(open(sys.argv[1])).get("id") == sys.argv[2]: os.remove(sys.argv[1])
except (OSError, ValueError): pass' "$req" "$id" 2>/dev/null
  rm -f "$ans"   # an answer written since; one written after this line stays behind, read by no one
  echo "?"
}

colour_of() {   # role -> its colour (MM_COLOURS, "name=colour" words)
  local w; for w in $MM_COLOURS; do [ "${w%%=*}" = "$1" ] && { echo "${w#*=}"; return; }; done
}

transcript_of() {   # sessionId, role -> its transcript's path, or nothing
  "$PY" "$HERE/role_usage.py" transcript "$1" "$2" 2>/dev/null     # in the reviewer's folder or the role's own home
}

role_info() {   # role -> "status sessionId pid", or "absent - -" when it is not running; "unknown - -" and status 1
                # when the running sessions cannot be read - never "absent" (the one reader, role_sessions.running:
                # notes/design/one-live-reader-2026-12-06.md, condition 3). A caller comparing to "absent" takes
                # unknown as running, so it waits or does nothing; its sid and pid are "-".
  "$PY" "$HERE/role_sessions.py" --running "$1" 2>/dev/null
}

role_state() {   # role -> its status from `claude agents` (idle, busy, ..., or absent), with a busy role whose turn has
                 # ended counted idle: `claude agents` says busy while a background task of its own runs (a watcher
                 # loop, a `board.py wait`) - role_usage.turn_ended, as the Board reads it
  local info st sid
  info=$(role_info "$1"); st=${info%% *}; sid=$(echo "$info" | cut -d' ' -f2)
  if [ "$st" = "busy" ] && "$PY" -c 'import sys; sys.path.insert(0, sys.argv[1]); import role_usage
sys.exit(0 if role_usage.turn_ended(*sys.argv[2:]) else 1)' "$HERE" "$sid" "$1" 2>/dev/null; then st=idle; fi
  echo "$st"
}

# ITS LAST MESSAGE SAYS IT IS READY TO CLEAR (the reviewer, 2026-10-11, Board #12: "If the last thing in an agent's
# transcript is landed or ready to clear, don't wait for it to be idle"): sessionId, role -> success when the last thing
# in its transcript - after any prompt put to it - is its own message saying so: either closing sentence, the rule and
# its reader role_usage.py's (closing, said_closing), which the day's Stop hook asks too. At night both mean the same:
# cleared and exited, nothing started.
said_ready() {
  local f; f=$(transcript_of "$1" "$2")
  [ -n "$f" ] || { [ -n "$("$PY" "$HERE/role_sessions.py" --pi "$1" said 2>/dev/null)" ]; return; }
  "$PY" "$HERE/role_usage.py" closing "$f" >/dev/null 2>&1
}

is_bg() { case " ${MM_BACKGROUND:-} " in *" $1 "*) return 0 ;; esac; return 1; }   # run in the background, by the config

only_its_own() {   # [ROLE] -> fails, saying so, when a role's session runs this and it would stop or type into another
  # role's background session (ROLE's; with none, any). background.py refuses each (Board #181 A), and what the scripts
  # say of a step that failed - words in its prompt, still running - would name another cause (#2406, LOW 2)
  local me="${MISHMERET_ROLE:-${CLAUDE_CODE_AGENT:-}}" r
  [ -n "$me" ] || return 0
  for r in ${1:-${MM_BACKGROUND:-}}; do
    is_bg "$r" && [ "$r" != "$me" ] || continue
    echo "$(basename "$0"): this is $me's session, and $r runs in the background: no role stops or types into another's" \
         "session. The watch does it, or the reviewer in a terminal of their own" >&2
    return 1
  done
}

place_of() {   # role pid -> where the scripts reach its session: its pane in the roles' session (its claude process is a
               # child of the pane's shell), or bg.<role> for one in the background (term.sh); or nothing
  [ "${2:--}" = "-" ] && return
  if is_bg "$1" && [ "$("$PY" "$HERE/role_sessions.py" --kind "$1" 2>/dev/null)" = background ]; then echo "bg.$1"
  else term_pane_of_pid "$SESSION" "$2"; fi
}

pane_of() { place_of "$1" "$(role_info "$1" | cut -d' ' -f3)"; }   # role -> that, its session looked up

run_going() {   # a night run's lock folder -> success unless the run that wrote its process id there is gone (a lock
                # with no id counts as going, as every lock did before the id was kept)
  local p; p=$(cat "$1/pid" 2>/dev/null) || return 0
  kill -0 "$p" 2>/dev/null
}

alert() {   # text title -> a notification on the Mac: both as osascript's arguments, never spliced into its script; and
            # no quote escaped inside a quote, for the role guard reads these scripts (agents.sh's tell and the night
            # run's notify, two copies merged: notes/PLAN-AUDIT-FIXES.md, item 4)
  osascript -e 'on run a' -e 'display notification (item 1 of a) with title (item 2 of a)' -e 'end run' "$1" "$2" >/dev/null 2>&1
}

going_run() {   # -> the lock of a night run that is going (<state_dir>/night/<its date>/.running), or nothing
  local l
  for l in "$MM_STATE_DIR"/night/*/.running; do
    if [ -d "$l" ] && run_going "$l"; then echo "$l"; return; fi
  done
}
