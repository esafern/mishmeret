#!/bin/bash
# agents.sh - start the project's role sessions in one window, one pane each, each pane labelled in its role's colour -
# tmux's, or WezTerm's (the config's `terminal`; every terminal step is term.sh's, sourced by agents-lib.sh).
#
#   bash agents.sh             start them; if the roles' tmux session (the config's tmux_session) is already running, start again each role whose
#                              pane is back at its shell, then attach to it
#   bash agents.sh --restart   stop the roles' running tmux session first, then start them again. This ends every role
#                              session in it, whatever it is doing - let each finish first.
#   bash agents.sh --resume    as with no option, but each role is started by RESUMING its last session, with its
#                              context (`claude --resume <id>`) - for when the roles stopped without finishing (2026-10-11
#                              17:51: their tmux server ended under them). A role whose last session is still running
#                              is not started again; one with no session starts fresh. Not after a night run:
#                              those sessions were closed on purpose, and start fresh.
#   bash agents.sh --next ROLE PANE [exit]
#                              the Stop hook's (finish_hook.py), never typed by hand: ROLE's session in PANE has said
#                              its closing sentence - /clear, /exit, and ROLE started again in that pane; with `exit`
#                              (the longer sentence, "... ready to clear and exit.") nothing is started. Below, NEXT.
#   bash agents.sh --watch     launchd's, every minute (agents-morning.sh --install-watch): each on-call role due a start
#                              is started in its pane, each due its finish is typed the finish-and-exit command. Below.
#   bash agents.sh ROLE        start that one role in its pane (an on-call role the reviewer wants; the page's Start).
# A role on call (its config's `on_call`, notes/PLAN-RELATIONSHIPS.md) that is not `morning` is left to its work at a
# start: its pane is made, and the watch starts it.
#
# Each role starts as START_HERE says: from the main clone, `claude --agent <role> --name <role>`.
# The session recap is turned on for every role by .claude/settings.json (CLAUDE_CODE_ENABLE_AWAY_SUMMARY), not here:
# Claude Code turns it off for a session started with --agent unless that is set.
# The label on each pane's top border is tmux's own, so it keeps its colour whatever Claude Code does to the pane's title
# (WezTerm has none: the tab's title names the session).
# The colours are the roles' (the config's, as their agent files name them), as the hex values Claude Code draws them with.

set -u
# the clone, the roles and the session (the project's config): agents-lib.sh, shared with agents-morning.sh
. "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/agents-lib.sh"
MODE="${1:-}"

effort_of() {   # role -> "--effort X" for the effort its agent file names, since Claude Code does not apply an agent
                # file's effort itself - the user settings' would win (the reviewer, 2026-10-06: "go agents.sh");
                # nothing when it names none: a bare --effort took the next word, at --resume the prompt (M07)
  sed -n 's/^effort: *\([^ ][^ ]*\).*/--effort \1/p' "$DIR/${MM_AGENT_FILES//\{role\}/$1}" 2>/dev/null | head -1
}

# A ROLE RUN BY PI (notes/PLAN-PI-ROLE.md; the config's `runner: pi`): pi has no --agent and runs no Claude Code hook, so
# it is started with Mishmeret's guard extension beside this script (its tree is the pin the project's shim names) and
# no other extension; its effort as pi's --thinking, its agent file appended to the system prompt, and the agent
# file's initialPrompt as its first message (Claude Code sends that itself)
is_pi() { case " $MM_PI_ROLES " in *" $1 "*) return 0 ;; esac; return 1; }
pi_line() {   # role -> the command that starts it under pi
  local agent="$DIR/${MM_AGENT_FILES//\{role\}/$1}" first
  local line="cd '$DIR' && $CLEAN pi --no-extensions --name $1 --role $1 -e '$HERE/pi_guard.ts'"
  line="$line$(sed -n 's/^effort: *\([^ ][^ ]*\).*/ --thinking \1/p' "$agent" 2>/dev/null | head -1)"
  [ -f "$agent" ] && line="$line --append-system-prompt '$agent'"
  # the skills: pi reads no .claude/skills/, and a link in its own folder only in a trusted project (measured,
  # notes/PLAN-SHIPPED-SKILLS.md) - so the shipped ones by their tree, each the config's parts take
  # (notes/PLAN-SKILLS-REACH.md), and the project's own one by one, its mishmeret-* links left out (girsa-verifier's
  # NOTE 2 on the plan: no skill twice)
  line="$line $(python3 "$HERE/link_skills.py" --pi)"
  local d; for d in "$DIR"/.claude/skills/*/; do
    [ -d "$d" ] && [ ! -L "${d%/}" ] && line="$line --skill '${d%/}'"
  done
  first=$(sed -n 's/^initialPrompt: *"\{0,1\}\(.*[^"]\)"\{0,1\} *$/\1/p' "$agent" 2>/dev/null | head -1)
  [ -n "$first" ] && line="$line '${first//\'/\'\\\'\'}'"
  echo "$line"
}

# THE AGENTS' TMUX SETTINGS, LOADED EVERY TIME (the reviewer, 2026-10-11: "control-a z doesn't work today for zooming"):
# the config's tmux_conf (here ~/.tmux-agents.conf) holds the Ctrl-A prefix, Alt+z zoom and mouse; nothing loaded it, so the tmux server agents.sh
# started on 2026-10-09 ran on tmux's defaults. Loaded into the server whenever this script starts or attaches.
TMUX_CONF="$MM_TMUX_CONF"
load_tmux_conf() { term_conf "$TMUX_CONF"; }

# THE SKILLS MISHMERET SHIPS (notes/PLAN-SHIPPED-SKILLS.md, notes/PLAN-SKILLS-REACH.md): link_skills.py links each skill
# of the tree this script runs from, whose config parts the project has, into the project's .claude/skills/ at every
# start, so a pin bump moves them all at the next start - the same module setup_project.py's start lines run. Not
# committed - a link holds this machine's path: the project's .gitignore lists .claude/skills/mishmeret-*.
python3 "$HERE/link_skills.py" "$DIR"

# RESUME (the reviewer, 2026-10-11: "build the agents.sh resume option"): each role's last session in this clone, from
# role_sessions.py - "ROLE<tab>ID<tab>WHEN", "ROLE<tab>live<tab>ID" or "ROLE<tab>none".
# A ROLE WHOSE SESSION IS RUNNING ELSEWHERE IS NEVER STARTED AGAIN, in any mode (the reviewer, 2026-10-25: "confirm it will
# not restart this sessions or other low-consumption sessions currently running" - an operator running outside tmux, its
# pane back at the shell, would have got a second operator)
# AN UNREAD LIST STARTS NOTHING (mishmeret-architect's condition 6, notes/design/one-live-reader-2026-12-06.md): it cannot
# show that a role is not running elsewhere - said, before anything is typed or killed (--restart's kill is below).
# Nor can any other failure of role_sessions.py (mishmeret-verifier's LOW 4)
SESSIONS=""   # --next sets none: its role's last session is the one just exited (below)
if [ "$MODE" != "--next" ]; then
  SESSIONS=$("$PY" "$HERE/role_sessions.py" $ROLES); rc=$?
  if [ "$rc" != 0 ]; then
    if [ "$rc" = 3 ]; then why="the running sessions could not be read (claude agents)"
    else why="role_sessions.py failed (rc $rc)"; fi
    why="$why - nothing started: a role running elsewhere is never started again"
    if [ "$MODE" = "--watch" ]; then
      mkdir -p "$MM_STATE_DIR"; echo "$(date '+%F %H:%M:%S') : the watch: $why" >> "$MM_STATE_DIR/next.log"; exit 0
    fi
    echo "agents.sh: $why. Run it again once that is fixed." >&2; exit 1
  fi
fi
if [ "$MODE" = "--resume" ]; then
  echo "Resuming each role's last session:"; printf '%s\n' "$SESSIONS" | sed 's/^/  /'
fi
session_of() { printf '%s\n' "$SESSIONS" | awk -F'\t' -v r="$1" '$1 == r { print $2; exit }'; }

# A ROLE STARTS WITH NO PROJECT CONFIG INHERITED (girsa-architect's answer 2 on notes/PLAN-START-SCRIPTS.md): its
# config is its own tree's, set by its own shim; a pane's shell holds the tmux server's environment, which is nobody's
# hand - an unmarked config there was kept by the shim in every role's worktree (the first project's 2026-11-05)
CLEAN="env -u MISHMERET_CONFIG -u MISHMERET_CONFIG_BY_SHIM"
start_role() {   # pane-id role colour; fails when the role is left alone (its last session is running elsewhere)
  term_tag "$1" role "$2"
  term_tag "$1" colour "$3"
  local sid; sid=$(session_of "$2")
  if [ "$sid" = "live" ]; then
    term_send "$1" "echo '$2: its last session is still running elsewhere - not started again here'"
    return 1
  fi
  if is_pi "$2"; then   # started fresh, never resumed: its sessions are pi's, not in Claude Code's transcripts
    if [ ! -f "$HERE/pi_guard.ts" ]; then
      term_send "$1" "echo '$2: not started - its runner is pi, and the guard extension $HERE/pi_guard.ts is missing'"
      return 1
    fi
    term_send "$1" "$(pi_line "$2")"
    return
  fi
  if [ "$MODE" = "--resume" ]; then
    case "$sid" in
      ""|none) ;;                                       # no earlier session: started fresh, below
      *) term_send "$1" "cd '$DIR' && $CLEAN claude --resume $sid --agent $2 --name $2 $(effort_of "$2") 'agents.sh --resume: this session stopped without finishing (its pane closed) and is resumed here with its context. A command that was running when it stopped did not finish - check the state of what you were doing before you go on.'"
         return ;;
    esac
  fi
  # NO OPENING PROMPT HERE: the agent file's `initialPrompt` sends the brief's line itself, so typing it too sent it twice
  # (the reviewer, 2026-10-25: "each command line includes the start prompt as a parameter which is duplicative").
  # What woke it (WOKEN, the one start's) goes to its start's record (board_hook.py, notes/PLAN-RELATIONSHIPS.md)
  term_send "$1" "cd '$DIR' && $CLEAN ${WOKEN:+MISHMERET_WOKEN='$WOKEN' }claude --agent $2 --name $2 $(effort_of "$2")"
}

# WHAT --next, --watch AND A ROLE STARTED BY NAME SHARE: what is said, and the pane's prompt read before typing into it
mkdir -p "$MM_STATE_DIR"
role=""; pane=""
say() { echo "$(date '+%F %H:%M:%S') $role: $*" >> "$MM_STATE_DIR/next.log"; }
# ON THE BOARD TOO (notes/PLAN-RELATIONSHIPS.md step 1: the first project's next.log, 39 finished roles not started
# again since 2026-11-10, each a log line and a notification at most): why, one of board.py's NOT_STARTED
board_row() { [ -n "$role" ] && "$PY" "$HERE/board.py" not-started --role "$role" --why "$1" >/dev/null 2>&1 \
  || say "its Board row ($1) could not be written"; }
tell() { local why="$1"; shift; say "told you: $*"; alert "$role: $*" "$MM_PROJECT: a finished session"; board_row "$why"; }   # agents-lib.sh
at_shell() { case "$(term_cmd "$pane")" in zsh|-zsh|bash|-bash|sh|-sh) return 0 ;; esac; return 1; }
in_prompt() {   # -> what stands in the pane's prompt, typed and not sent: nothing when it is empty, "?" when no prompt is found
  term_capture "$pane" -e | python3 -c '
import re, sys
mark = chr(0x276f) + chr(0xa0)
lines = [line for line in sys.stdin.buffer.read().decode("utf-8", "replace").splitlines() if mark in line]
rest = lines[-1].split(mark, 1)[1] if lines else "?"
print("" if rest.startswith(chr(27) + "[2m") else re.sub(chr(27) + "[^m]*m", "", rest).strip())'
}
typed_then() {   # the line to type: typed only into an empty prompt; fails, saying why, when it is not
  local has; has=$(in_prompt)
  if [ "$has" = "?" ]; then tell prompt "its prompt could not be read - $1 not typed; finish closing it by hand, then: bash agents.sh"; return 1; fi
  if [ -n "$has" ]; then tell words "words are standing in its prompt - $1 not typed over them; type /clear and /exit there, then: bash agents.sh"; return 1; fi
  term_send "$pane" "$1"
}
# THE ONE START (notes/PLAN-RELATIONSHIPS.md step 2; girsa-architect's D1: --next's bounds, one function that --next,
# --watch and a role started by name call): never while a night run is going (one actor on a pane), never twice in ten
# minutes (the stamp <state_dir>/ROLE.next-started) - else a role that leaves with its work undone is started each pass
start_bounded() {   # pane role colour woken -> 0 typed; 2 a night run is going ($lock); 3 started here in the last ten minutes
  lock=$(going_run); [ -z "$lock" ] || return 2
  local stamp="$MM_STATE_DIR/$2.next-started"
  [ -z "$(find "$stamp" -mmin -10 2>/dev/null)" ] || return 3
  touch "$stamp"
  WOKEN="$4" start_role "$1" "$2" "$3"
}
pane_for_role() {   # role -> its pane in the roles' session (the one agents.sh tagged), made - and the session - when missing
  local p r c
  while read -r p r c; do [ "$r" = "$1" ] && { echo "$p"; return; }; done < <(term_has "$SESSION" && term_list "$SESSION")
  if term_has "$SESSION"; then
    p=$(term_list "$SESSION" | tail -1 | cut -d' ' -f1)
    p=$(term_split "$p" down "$DIR")
  else
    p=$(term_new "$SESSION" "$DIR") || return 1
    load_tmux_conf
  fi
  term_tag "$p" role "$1"; term_tag "$p" colour "$(colour_of "$1")"
  echo "$p"
}
is_called() { case " $MM_CALLED " in *" $1 "*) return 0 ;; esac; return 1; }   # on call, left to its work at a start

# NEXT - A FINISHED SESSION IS CLEARED, EXITED AND STARTED AGAIN IN ITS PANE (the reviewer, 2026-11-10, the first
# project's Board #183: "during the day I want to clear a session after landing, then exit and start a new one. in the
# even [evening] after I'm idle I want the night run to exit and not restart"; and "add finish-and-exit": after that
# command's sentence nothing is started, whoever typed it). Started detached by the Stop hook; what it does is said to
# <state_dir>/next.log, and to you when it stops short.
# - ONLY IN THE PANE agents.sh GAVE THAT ROLE (its @role): nothing is typed into another's pane.
# - A NIGHT RUN GOING, IT STANDS DOWN (girsa-architect, 2026-11-10: one actor on a pane, and the rule's one home is
#   here, not the hook): the run reads the sentence itself, clears and exits, starts nothing. Looked for before
#   /clear and again before the start - a run begun in between finds the pane cleared and exited, not started.
#   A lock whose run is gone is no lock (agents-lib.sh, run_going). Said to you when the run had not asked that role.
# - NOTHING IS TYPED OVER WORDS STANDING IN THE PROMPT (girsa-verifier's MEDIUM 1 on the plan: by day you are at the
#   keyboard - on record, typing in a pane 135 s after its closing sentence; a /clear typed then would send your
#   half-typed words with it as a message). The prompt is read before /clear and before /exit: its line is the last
#   holding "❯" and a no-break space (a message already sent has a plain space), and its dim text is Claude Code's
#   own suggestion, not yours (measured, 2.1.322). Words there, or no prompt found: it stands down and says so.
# - NOT STARTED TWICE IN TEN MINUTES (its MEDIUM 2: nothing else bounds a role that finishes, is started, and finishes
#   again, with nobody watching): the second time it is cleared and exited, and you are told.
if [ "$MODE" = "--next" ]; then
  role="${2:-}"; pane="${3:-}"; how="${4:-}"
  [ -n "$role" ] && [ -n "$pane" ] && [ "$(term_tag_of "$pane" role)" = "$role" ] \
    || { say "pane $pane was not given to it by agents.sh - nothing typed"; board_row pane; exit 0; }
  lock=$(going_run)
  if [ -n "$lock" ]; then
    if [ -e "$(dirname "$lock")/$role.land-sent" ]; then say "the night run ($lock) asked it to finish - left to that run"
    else tell night "finished while a night run is going ($lock) - that run closes it, and it is not started again; bash agents.sh starts it"; fi
    exit 0
  fi
  sleep 2; typed_then "/clear" || exit 0; sleep "$MM_NIGHT_GAP"; typed_then "/exit" || exit 0
  n=0; until at_shell; do
    n=$((n + 1)); [ "$n" -le 60 ] || { tell shell "cleared, but its pane is not back at its shell a minute after /exit - not started again"; exit 0; }
    sleep 1
  done
  if [ "$how" = "exit" ]; then say "cleared and exited - not started again (its sentence asked for that)"; exit 0; fi
  SESSIONS=""   # its last session is the one just exited, not one running elsewhere
  start_bounded "$pane" "$role" "$(term_tag_of "$pane" colour)" "again"
  case $? in
    2) tell night "cleared and exited; a night run began meanwhile ($lock) - not started again; bash agents.sh starts it"; exit 0 ;;
    3) tell twice "finished again within ten minutes of being started here - cleared and exited, not started a second time; bash agents.sh starts it"; exit 0 ;;
  esac
  say "cleared, exited and started again in $pane"
  exit 0
fi

# THE WATCH (notes/PLAN-RELATIONSHIPS.md step 2; launchd's, every minute - agents-morning.sh --install-watch): one pass.
# Each on-call role board.py names due (`due`): a start, through the one start; or its finish - the project's
# finish-and-exit command typed into its empty prompt, after which finish_hook.py clears and exits it as for any
# finish. A night run going, it stands down (one actor on a pane).
if [ "$MODE" = "--watch" ]; then
  [ -z "$(going_run)" ] || exit 0
  "$PY" "$HERE/board.py" due > "$MM_STATE_DIR/due.txt" 2>> "$MM_STATE_DIR/next.log" || { say "the watch: board.py due failed"; exit 0; }
  while IFS=$'\t' read -r role what why; do
    # A FINISH GOES ONLY TO THE PANE ITS SESSION RUNS IN (notes/PLAN-LIVE-ELSEWHERE.md; mishmeret-verifier's MEDIUM 1):
    # the pane whose shell is its claude's parent (pane_of, as the night run finds it) and tagged for it. Else it runs
    # elsewhere - its own terminal, or its pane back at its shell or holding another session: no pane made, nothing
    # typed, said and notified once a session, as the night run does (before: a pane made, a line each minute).
    # Its session read once here (pane_of's rule on that one read). Found in no pane and no session read - gone since
    # due() read it (ended, or `claude agents` failed: "absent - -") - is not elsewhere: said, nothing done, no
    # notification or mark (mishmeret-verifier's LOW 1 on be87822)
    if [ "$what" = "finish" ]; then
      read -r _ sid pid < <(role_info "$role")
      pane=""; [ "${pid:--}" = "-" ] || pane=$(term_pane_of_pid "$SESSION" "$pid")
      if [ -z "$pane" ] || [ "$(term_tag_of "$pane" role)" != "$role" ]; then
        if [ "${sid:--}" = "-" ]; then say "the watch: due its finish ($why), but its session could not be read - nothing done"; continue; fi
        [ "$(cat "$MM_STATE_DIR/$role.elsewhere-said" 2>/dev/null)" = "$sid" ] && continue
        echo "$sid" > "$MM_STATE_DIR/$role.elsewhere-said"
        say "the watch: due its finish ($why), but it runs outside the pane agents.sh gave it - nothing typed; finish it where it runs"
        alert "$role: due its finish ($why), but it runs outside its pane - finish it where it runs" "$MM_PROJECT: the watch"
        continue
      fi
    else
      pane=$(pane_for_role "$role") || { say "the watch: no pane for it - nothing done"; continue; }
    fi
    if [ "$what" = "start" ]; then
      at_shell || { say "the watch: due a start ($why), but its pane is not at its shell - nothing typed"; continue; }
      start_bounded "$pane" "$role" "$(colour_of "$role")" "$why"
      case $? in
        0) say "the watch: started in $pane ($why)" ;;
        3) say "the watch: due a start ($why), but started here in the last ten minutes - not started" ;;
      esac
    elif [ -z "${MM_NIGHT_FINISH_EXIT_COMMAND:-}" ]; then
      say "the watch: due its finish ($why), but the config names no night.finish_exit_command - nothing typed"
    # ONCE A SESSION (mishmeret-verifier's MEDIUM 1, notes/PLAN-OWN-FINISH.md): a finish that did not end with its
    # sentence leaves the role idle and due - typed again each pass, it would be asked to finish every minute
    elif sid=$(role_info "$role" | cut -d' ' -f2); [ "$sid" != "-" ] && [ "$(cat "$MM_STATE_DIR/$role.finish-typed" 2>/dev/null)" = "$sid" ]; then
      say "the watch: due its finish ($why), but it was typed in this session already - not typed again"
    elif [ -n "$(in_prompt)" ]; then      # words standing there, or no prompt found: the next pass looks again
      say "the watch: due its finish ($why), but its prompt is not empty - nothing typed"
    else
      term_send "$pane" "$MM_NIGHT_FINISH_EXIT_COMMAND" && echo "$sid" > "$MM_STATE_DIR/$role.finish-typed" &&
        say "the watch: its finish typed ($why)"
    fi
  done < "$MM_STATE_DIR/due.txt"
  exit 0
fi

# A ROLE STARTED BY NAME (`bash agents.sh ROLE`; the reviewer's Q4 - the page's Start runs it too): in its pane, through
# the one start
if [ -n "$MODE" ] && [ "${MODE#--}" = "$MODE" ]; then
  case " $ROLES " in *" $MODE "*) ;; *) echo "agents.sh: $MODE is not a role with a pane: one of $ROLES" >&2; exit 2 ;; esac
  role="$MODE"; pane=$(pane_for_role "$role") || exit 1
  at_shell || { echo "agents.sh: $role's pane is not at its shell - nothing typed" >&2; exit 1; }
  start_bounded "$pane" "$role" "$(colour_of "$role")" "by hand"
  case $? in
    0) echo "$role: started in $pane"; exit 0 ;;
    2) echo "$role: a night run is going ($lock) - not started" >&2; exit 1 ;;
    3) echo "$role: started here in the last ten minutes - not started again" >&2; exit 1 ;;
    *) exit 1 ;;
  esac
fi

if term_has "$SESSION"; then
  if [ "${1:-}" = "--restart" ]; then
    term_kill "$SESSION"
  else
    # A ROLE WHOSE PANE IS BACK AT ITS SHELL IS STARTED AGAIN IN IT (the reviewer, 2026-10-10: "it opened all the panes but
    # i had to manually start each agent" - the night run had closed the roles and left the session and its panes)
    started=""
    while read -r pane role cmd; do
      [ -n "$role" ] || continue
      is_called "$role" && continue        # on call: its work starts it (the watch), or `bash agents.sh ROLE`
      case "$cmd" in
        zsh|-zsh|bash|-bash|sh|-sh) start_role "$pane" "$role" "$(term_tag_of "$pane" colour)" && started="$started $role" ;;
      esac
    done < <(term_list "$SESSION")
    if [ -n "$started" ]; then echo "The roles' session '$SESSION' is already running - started again:$started. Attaching."
    else echo "The roles' session '$SESSION' is already running, every role in it - attaching. To stop it and start again: bash agents.sh --restart"; fi
    load_tmux_conf
    term_attach "$SESSION"
  fi
fi

# Each pane is addressed by the id tmux returns when it is made, so a later split never moves a role to another pane.
# THE ORDER IS THE LAYOUT: "tiled" fills its grid in pane order, two to a row, the fifth alone and full width - so the
# steward and the architect on top, the operator and the verifier in the middle, the builder at the bottom (the
# reviewer, 2026-10-06: "oper and ver should be the middle two with ui and arch on the top"). Each split puts its new
# pane right after the one it splits, so splitting the newest pane each time keeps this order.
# The panes are made in the config's page_order (MM_LAYOUT), each split of the newest, across and down in turn; then
# each role started in the config's order (MM_ROLES), in its colour (MM_COLOURS).
PANES=""; prev=""; across=1
for role in $MM_LAYOUT; do
  if [ -z "$prev" ]; then
    prev=$(term_new "$SESSION" "$DIR") || exit 1
    load_tmux_conf
  else
    if [ "$across" = 1 ]; then dir=across; across=0; else dir=down; across=1; fi
    prev=$(term_split "$prev" "$dir" "$DIR")
  fi
  PANES="$PANES $role=$prev"
done
pane_for() { local w; for w in $PANES; do [ "${w%%=*}" = "$1" ] && { echo "${w#*=}"; return; }; done; }
for role in $ROLES; do
  if is_called "$role"; then          # on call: its pane made and tagged, the role left to its work (the watch)
    term_tag "$(pane_for "$role")" role "$role"; term_tag "$(pane_for "$role")" colour "$(colour_of "$role")"
  else
    start_role "$(pane_for "$role")" "$role" "$(colour_of "$role")"
  fi
done
operator=$(pane_for "$MM_OPERATOR_ROLE")

term_label "$SESSION"
term_layout "$SESSION"
term_focus "$operator"
term_attach "$SESSION"
