#!/bin/bash
# agents.sh - start the project's role sessions in one window, one pane each, each pane labelled in its role's colour -
# tmux's, or WezTerm's (the config's `terminal`; every terminal step is term.sh's, sourced by agents-lib.sh).
#
#   bash agents.sh             start them; if the roles' tmux session (the config's tmux_session) is already running, start again each role whose
#                              pane is back at its shell, then attach to it
#   bash agents.sh --restart   stop the roles' running tmux session first, then start them again. This ends every role
#                              session in it, whatever it is doing - let each finish first.
#   bash agents.sh --restart --no-fence
#                              the same, every role with no door to the hand (hand.py): the way back when the hand is
#                              broken, needing neither it nor a landing. It holds until a --restart without it.
#   bash agents.sh --hand      launchd's, kept running (agents-morning.sh --install-hand): the hand, hand.py
#   bash agents.sh --resume    as with no option, but each role is started by RESUMING its last session, with its
#                              context (`claude --resume <id>`) - for when the roles stopped without finishing (2026-10-11
#                              17:51: their tmux server ended under them). A role whose last session is still running
#                              is not started again; one with no session starts fresh. Not after a night run:
#                              those sessions were closed on purpose, and start fresh. A session that was KILLED is
#                              resumed by every start but --restart, with no option (below, comes_back)
#   bash agents.sh --next ROLE PANE [exit]
#                              the Stop hook's (finish_hook.py), never typed by hand: ROLE's session in PANE has said
#                              its closing sentence - /clear, /exit, and ROLE started again in that pane; with `exit`
#                              (the longer sentence, "... ready to clear and exit.") nothing is started; MM_CLOSE_TOKEN
#                              the hook's token for PANE's close file. Below, NEXT.
#   bash agents.sh --watch     launchd's, every minute (agents-morning.sh --install-watch): each on-call role due a start
#                              is started in its pane, each due its finish is typed the finish-and-exit command. Below.
#   bash agents.sh --cpu-watch launchd's, every minute (agents-morning.sh --install-cpu-watch): one CPU reading,
#                              cpu_watch.py's (notes/PLAN-CPU-WATCH.md); its own flags after it (--dry-run, --status)
#   bash agents.sh ROLE        start that one role in its pane (an on-call role the reviewer wants; the page's Start).
# A role on call (its config's `on_call`, notes/PLAN-RELATIONSHIPS.md) that is not `morning` is left to its work at a
# start, unless it was killed: its pane is made, and the watch starts it.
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
# THE CPU WATCH (notes/PLAN-CPU-WATCH.md): through the project's shim, so each run is the pinned commit's
[ "$MODE" = "--cpu-watch" ] && exec "$PY" "$HERE/cpu_watch.py" "${@:2}"
[ "$MODE" = "--hand" ] && exec "$PY" "$HERE/hand.py" "${@:2}"
case "$MODE" in --restart|--resume|--watch) only_its_own || exit 1 ;; --next) only_its_own "${2:-}" || exit 1 ;; esac
# THE DOORS (notes/PLAN-FENCE.md, item 7): a file, not a variable, so a role the watch starts later has none either
NO_FENCE="$MM_STATE_DIR/no-fence"
if [ "$MODE" = "--restart" ]; then
  case "${2:-}" in
    "") rm -f "$NO_FENCE" ;;
    --no-fence) mkdir -p "$MM_STATE_DIR"; : > "$NO_FENCE" || exit 1 ;;
    *) echo "agents.sh: --restart takes --no-fence or nothing, not $2" >&2; exit 2 ;;
  esac
fi
door() {   # role -> the start line's word that sends its Board writes and its landings to the hand; nothing without one
  # only a door that the hand has made: the config names the role before the hand is installed
  [ -e "$NO_FENCE" ] || [ ! -S "$MM_STATE_DIR/doors/$1.sock" ] && return
  case " $MM_HAND " in *" $1 "*) printf "MISHMERET_DOOR='%s' " "$MM_STATE_DIR/doors/$1.sock" ;; esac
}
fenced() {   # role -> the start line's words that put it inside its fence, made now (fence.py); nothing for a role with
             # none. Fails, saying why, where it has one and it cannot be made: the role is then not started, never
             # started outside
  [ -e "$NO_FENCE" ] && return
  case " $MM_FENCED " in *" $1 "*) "$PY" "$HERE/fence.py" --start "$1" 2>&1 ;; esac
}

effort_of() {   # role -> "--effort X" for the effort its agent file names, since Claude Code does not apply an agent
                # file's effort itself - the user settings' would win (the reviewer, 2026-10-06: "go agents.sh");
                # nothing when it names none: a bare --effort took the next word, at --resume the prompt (M07)
  sed -n 's/^effort: *\([^ ][^ ]*\).*/--effort \1/p' "$DIR/${MM_AGENT_FILES//\{role\}/$1}" 2>/dev/null | head -1
}

# A ROLE RUN BY PI (notes/PLAN-PI-ROLE.md; the config's `runner: pi`): pi has no --agent and runs no Claude Code hook, so
# it is started with Mishmeret's guard extension beside this script (its tree is the pin the project's shim names) and
# no other extension. THE LINE IS pi_start.py's, the one setup_project.py prints too (notes/PLAN-PI-FIRST-CLASS.md,
# item 1; mishmeret-architect's condition 14): the agent file's model, effort, body and initialPrompt, the project's
# commands as prompt templates, the skills, its presence folder. What woke it goes on the line, as on Claude Code's.
# (is_pi is agents-lib.sh's, with the verbs' pi form.)
pi_line() {   # role -> the command that starts it under pi; fails, saying why, when the line cannot be made
  local line inside
  line=$("$PY" "$HERE/pi_start.py" "$1" 2>&1) || { echo "echo '$1: not started - pi_start.py failed: ${line//\'/}'"; return 1; }
  inside=$(fenced "$1") || { echo "echo '$1: not started - its fence could not be made: ${inside//\'/}'"; return 1; }
  echo "cd '$DIR' && $CLEAN $(door "$1")$(woken)$inside$line"
}
woken() {   # what woke the role, for its start's line: plain characters alone, since a shell reads that line (#161 A)
  [ -z "${WOKEN:-}" ] || printf "MISHMERET_WOKEN='%s' " "${WOKEN//[^A-Za-z0-9 #_-]/}"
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
# role_sessions.py - "ROLE<tab>ID<tab>WHEN", "ROLE<tab>live<tab>ID" or "ROLE<tab>none", with why where there is one.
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
said_at() {   # place role words -> said where it would have started: its pane; in the background, here and in next.log
  local role="$2"
  case "$1" in bg.*) echo "agents.sh: $2: $3" >&2; say "$3" ;; *) term_send "$1" "echo '$2: $3'" ;; esac
}
says_why() { case "$1" in bg.*) echo "$MM_STATE_DIR/next.log says why" ;; *) echo "its pane says why" ;; esac; }
# A KILLED ROLE COMES BACK WITH ITS WORK (notes/PLAN-TMUX-SERVERS.md, step 1): a session ended from outside is resumed by
# whatever starts its role next, --resume or not; board.py's `killed` reads which, at most twice in a day
WENT_ON=""     # the roles that this run resumed
comes_back() { "$PY" "$HERE/board.py" comes-back --role "$@" 2>/dev/null; }   # role [--unfinished] -> that session's id
resumed_words() {   # what a resumed session is told first: why it stopped, and what started it again
  local how="agents.sh --resume: this session stopped without finishing (its pane closed)"
  [ "$MODE" = "--resume" ] || how="agents.sh: this session was killed (its pane, its terminal or the tmux server ended)"
  [ -z "${WOKEN:-}" ] || how="$how, was started again (${WOKEN//[^A-Za-z0-9 #_-]/})"
  echo "$how and is resumed here with its context. A command that was running when it stopped did not finish - check the state of what you were doing before you go on."
}
view_in() {   # pane role colour -> the pane shows its background role, now and after each start (background.py, view)
  term_tag "$1" role "$2"; term_tag "$1" colour "$3"
  term_send "$1" "cd '$DIR' && $CLEAN MISHMERET_CONFIG='$MISHMERET_CONFIG' '$PY' '$HERE/background.py' view $2"
}
bg_up() {   # role colour -> a background role started, unless it runs or is left to its work; fails when it was not
  left_to_work "$1" && return 1
  [ "$(role_info "$1")" = "absent - -" ] && start_role "bg.$1" "$1" "$2"
}
# THE LINE FROM A FILE (notes/PLAN-SESSION-FAULTS.md; the operator's #308): typed before the pane's shell has its line
# editor up, a line is cut at the terminal's MAX_CANON (1,024 bytes on macOS) - the architect's was 1,394, and pi
# started without its skills. The shell reads the file instead; its `cd` stays the pane's, as typed
from_file() {   # pane role line -> the line read by the pane's shell from the role's start file; fails, saying so, when not
  local file="$MM_STATE_DIR/start-$2.sh"
  if ! printf '%s\n' "$3" > "$file"; then
    term_send "$1" "echo '$2: not started - its start line could not be written to $file'"
    return 1
  fi
  term_send "$1" ". '$file'"
}
start_role() {   # pane-id role colour; fails when the role is left alone (its last session is running elsewhere); 142
                 # when its line was cut off (term.sh, limited)
  term_tag "$1" role "$2"
  term_tag "$1" colour "$3"
  local sid; sid=$(session_of "$2")
  if [ "$sid" = "live" ]; then
    said_at "$1" "$2" "its last session is still running elsewhere - not started again here"
    return 1
  fi
  if config_pi "$2"; then   # started fresh, never resumed: its sessions are pi's, not in Claude Code's transcripts
    if [ ! -f "$HERE/pi_guard.ts" ]; then
      term_send "$1" "echo '$2: not started - its runner is pi, and the guard extension $HERE/pi_guard.ts is missing'"
      return 1
    fi
    # NEVER TWO SESSIONS UNDER ONE NAME (mishmeret-architect's condition 18): a session named for it already running -
    # pi's, or a Claude Code one left from before its runner was pi, which a SendMessage would still reach - or the
    # running sessions unread: not started
    local info; info=$(role_info "$2")
    if [ "${info%% *}" != "absent" ]; then
      term_send "$1" "echo '$2: not started - a session named $2 is running (${info%% *}, pid ${info##* }), or the running sessions could not be read'"
      return 1
    fi
    local line rc; line=$(pi_line "$2"); rc=$?
    from_file "$1" "$2" "$line" && return $rc
    return
  fi
  local inside; inside=$(fenced "$2") || {
    said_at "$1" "$2" "not started - its fence could not be made: ${inside//\'/}"; return 1; }
  local goes=""       # the session that it goes on with, its latest; none: started fresh
  case "$sid" in ""|none) ;; *) if [ "$MODE" = "--resume" ] || [ "$(comes_back "$2")" = "$sid" ]; then goes="$sid"; fi ;; esac
  [ -z "$goes" ] || WENT_ON="$WENT_ON $2"
  # IN THE BACKGROUND (notes/PLAN-BACKGROUND.md): the same start with no pane, its values by its session's settings.
  # Both given each time: a --next has its last session's in its own environment
  case "$1" in bg.*)
    local out how='start "$2"'
    [ -z "$goes" ] || how='resume "$2" "$goes" "$(resumed_words)"'
    out=$(cd "$DIR" && eval "MISHMERET_WOKEN= MISHMERET_DOOR= $(door "$2")$(woken)term_bg $how $(effort_of "$2")" 2>&1) \
      || { said_at "$1" "$2" "not started - $out"; return 1; }
    return 0 ;;
  esac
  # NO OPENING PROMPT HERE: the agent file's `initialPrompt` sends the brief's line itself, so typing it too sent it twice
  # (the reviewer, 2026-10-25: "each command line includes the start prompt as a parameter which is duplicative").
  # What woke it (WOKEN, the one start's) goes to its start's record (board_hook.py, notes/PLAN-RELATIONSHIPS.md)
  local line; line="cd '$DIR' && $CLEAN $(door "$2")$(woken)${inside}claude --agent $2 --name $2 $(effort_of "$2")"
  [ -z "$goes" ] || line="cd '$DIR' && $CLEAN $(door "$2")$(woken)${inside}claude --resume $goes --agent $2 --name $2 $(effort_of "$2") '$(resumed_words)'"
  if [ -n "$inside$goes" ]; then from_file "$1" "$2" "$line"; else term_send "$1" "$line"; fi
}

# WHAT --next, --watch AND A ROLE STARTED BY NAME SHARE: what is said, and the pane's prompt read before typing into it
mkdir -p "$MM_STATE_DIR"
role=""; pane=""
say() { echo "$(date '+%F %H:%M:%S') $role: $*" >> "$MM_STATE_DIR/next.log"; }
# ON THE BOARD TOO (notes/PLAN-RELATIONSHIPS.md step 1: the first project's next.log, 39 finished roles not started
# again since 2026-11-10, each a log line and a notification at most): why, one of board.py's NOT_STARTED
board_row() { [ -n "$role" ] && "$PY" "$HERE/board.py" not-started --role "$role" --why "$1" >/dev/null 2>&1 \
  || say "its Board row ($1) could not be written"; }
tell() { local why="$1"; shift; say "told you: $*"; alert "$role: $*" "$MM_NICKNAME: a finished session"; board_row "$why"; }   # agents-lib.sh
at_shell() { pane_at_shell "$pane"; }
pane_at_shell() { case "$(term_cmd "$1")" in zsh|-zsh|bash|-bash|sh|-sh) return 0 ;; esac; return 1; }
in_prompt() {   # -> what stands in the pane's prompt, typed and not sent: nothing when it is empty, "?" when no prompt is found
  term_capture "$pane" -e | python3 -c '
import re, sys
mark = chr(0x276f) + chr(0xa0)
text = sys.stdin.buffer.read().decode("utf-8", "replace")     # the box down to its rule: a draft may begin with a blank line
rest = text.rsplit(mark, 1)[1].split(chr(0x2500), 1)[0] if mark in text else "?"
print("" if rest.startswith(chr(27) + "[2m") else re.sub(chr(27) + "[^m]*m", "", rest).strip())'
}
CLOSE_IT="type /clear and /exit there"     # by hand; --next's background form is below
typed_then() {   # the line to type: typed only into an empty prompt; fails, saying why, when it is not
  local has; has=$(in_prompt)
  if [ "$has" = "?" ]; then tell prompt "its prompt could not be read - $1 not typed; finish closing it by hand, then: bash agents.sh"; return 1; fi
  if [ -n "$has" ]; then tell words "words are standing in its prompt - $1 not typed over them; $CLOSE_IT, then: bash agents.sh"; return 1; fi
  # A STOP CUTS A TURN that a pane's /clear waits for (mishmeret-verifier's MEDIUM 2, #2347): work given since the sentence
  # is the same session's, so it is looked for last of all - its close file, then whether it is idle
  case "$pane" in bg.*)
    own_close || stood_down
    [ "$(role_state "$role")" = idle ] || { tell busy "it is working again, or could not be read - not stopped; when it is done, claude stop it, then: bash agents.sh $role"; return 1; } ;;
  esac
  term_send "$pane" "$1" || { tell prompt "$1 was not typed: the terminal did not take it - finish closing it by hand, then: bash agents.sh"; return 1; }
}
type_to() {   # role text -> 0 when typed into $pane's empty prompt (a pi role: sent by its extension, idle, editor empty);
              # else 1, why on stdout: "words", "busy", "?" (no prompt read, no answer), "held", "stale"
  if is_pi "$1"; then local a; a=$(pi_ask "$1" command "$2"); [ "$a" = sent ] && return 0; echo "$a"; return 1; fi
  case "$pane" in bg.*)     # the visit that types looks at the prompt: words typed between two visits went with the line
    term_send "$pane" "$2"
    case $? in 0) return 0 ;; 3) echo words ;; *) echo "?" ;; esac; return 1 ;;
  esac
  local has; has=$(in_prompt)
  if [ "$has" = "?" ]; then echo "?"; return 1; fi
  if [ -n "$has" ]; then echo words; return 1; fi
  term_send "$pane" "$2" || { echo "?"; return 1; }
}
# THE ONE START (notes/PLAN-RELATIONSHIPS.md step 2; girsa-architect's D1: --next's bounds, one function that --next,
# --watch and a role started by name call): never while a night run is going (one actor on a pane), never twice in ten
# minutes (the stamp <state_dir>/ROLE.next-started) - else a role that leaves with its work undone is started each pass.
# THE START READ BACK (#47): a line typed into a pager was lost, and its stamp blocked every pass ten minutes, saying
# nothing - so a start typed (start_role's 0) must take the pane off its shell within MM_START_WAIT seconds (15), else
# its stamp goes and 4 is returned. start_role's 1 (an echo typed, nothing started) keeps its stamp: the echo is typed
# once in ten minutes, as before.
start_bounded() {   # pane role colour woken -> 0 started; 1 not started, said in the pane; 2 a night run is going ($lock);
                    # 3 started here in the last ten minutes; 4 typed, or cut off, and the pane still at its shell
  lock=$(going_run); [ -z "$lock" ] || return 2
  local stamp="$MM_STATE_DIR/$2.next-started" i=0
  [ -z "$(find "$stamp" -mmin -10 2>/dev/null)" ] || return 3
  touch "$stamp"
  WOKEN="$4" start_role "$1" "$2" "$3" || { [ $? = 142 ] || return 1; rm -f "$stamp"; return 4; }
  while pane_at_shell "$1"; do
    i=$((i + 1)); [ "$i" -le "${MM_START_WAIT:-15}" ] || { rm -f "$stamp"; return 4; }
    sleep 1
  done
}
# ONE ACTOR AT THE START (notes/PLAN-TMUX-SERVERS.md, step 1): <state_dir>/starting, a lock folder with its process id,
# held from before the session is made (or --restart ends it) until its last role is typed. A watch pass between the two
# would find no pane tagged for a role, and start it beside this one. One left by a script that is gone, or ten
# minutes old - its process id another's by then - is no lock.
STARTING="$MM_STATE_DIR/starting"
going_start() {
  [ -d "$STARTING" ] && [ "$(cat "$STARTING/pid" 2>/dev/null)" != $$ ] && run_going "$STARTING" \
    && [ -z "$(find "$STARTING" -maxdepth 0 -mmin +10 2>/dev/null)" ]
}
# made first, and looked at only where that fails: of two that take it in one instant where none was there, one has it;
# where a dead start left one behind, both may (measured, #2778 note 1)
take_start() {
  mkdir "$STARTING" 2>/dev/null || {
    going_start && return 1
    rm -rf "$STARTING"; mkdir "$STARTING" 2>/dev/null || return 1
  }
  echo $$ > "$STARTING/pid"
  trap release_start EXIT
}
release_start() { [ "$(cat "$STARTING/pid" 2>/dev/null)" != $$ ] || rm -rf "$STARTING"; }
# ONE LAYOUT, WHOEVER MAKES THE SESSION (#426: the watch's own had three stacked panes and no label): agents.sh's start,
# or the watch when the session is gone.
# Each pane is addressed by the id tmux returns when it is made, so a later split never moves a role to another pane.
# THE ORDER IS THE LAYOUT: "tiled" fills its grid in pane order, two to a row, the fifth alone and full width - so the
# steward and the architect on top, the operator and the verifier in the middle, the builder at the bottom (the
# reviewer, 2026-10-06: "oper and ver should be the middle two with ui and arch on the top"). Each split puts its new
# pane right after the one it splits, so splitting the newest pane each time keeps this order.
# The panes are made in the config's page_order (MM_LAYOUT), each split of the newest, across and down in turn.
lay_out() {   # -> the roles' session made, a pane for each role with its name and colour; PANES, "role=pane" words
  local role prev="" across=1 dir
  PANES=""
  for role in $MM_LAYOUT; do
    if [ -z "$prev" ]; then
      prev=$(term_new "$SESSION" "$DIR") || return 1
      load_tmux_conf
    else
      if [ "$across" = 1 ]; then dir=across; across=0; else dir=down; across=1; fi
      # NO ID IS NO PANE (Board #203 A): to tmux an empty one is the active pane, another role's
      prev=$(term_split "$prev" "$dir" "$DIR") && [ -n "$prev" ] || {
        echo "agents.sh: no pane could be made for $role, so the roles' session is not whole - bash agents.sh --restart makes it anew" >&2
        return 1; }
    fi
    term_tag "$prev" role "$role"; term_tag "$prev" colour "$(colour_of "$role")"
    ! is_bg "$role" || view_in "$prev" "$role" "$(colour_of "$role")"
    PANES="$PANES $role=$prev"
  done
  term_label "$SESSION"
  term_layout "$SESSION"
}
pane_for() { local w; for w in $PANES; do [ "${w%%=*}" = "$1" ] && { echo "${w#*=}"; return; }; done; }
pane_for_role() {   # role -> its pane in the roles' session (the one agents.sh tagged), made - and the session - when missing
  local p r c list
  is_bg "$1" && { echo "bg.$1"; return; }          # none needed: a window that shows it is `bash agents.sh`'s
  term_has "$SESSION"
  case $? in
    0) ;;
    142) return 1 ;;             # no answer is not "no session" (term.sh, limited)
    *) take_start && lay_out >/dev/null || return 1
       release_start
       pane_for "$1"; return ;;
  esac
  # the list read whole first: left at the pane that matches, term_list wrote on into a closed pipe, and said so (#2507)
  # - and a session has a pane, so none listed is a list not read
  list=$(term_list "$SESSION"); [ -n "$list" ] || return 1
  while read -r p r c; do [ "$r" = "$1" ] && { echo "$p"; return; }; done <<< "$list"
  p=$(printf '%s\n' "$list" | tail -1 | cut -d' ' -f1)
  p=$(term_split "$p" down "$DIR") && [ -n "$p" ] || return 1
  term_tag "$p" role "$1"; term_tag "$p" colour "$(colour_of "$1")"
  echo "$p"
}
is_called() { case " $MM_CALLED " in *" $1 "*) return 0 ;; esac; return 1; }   # on call, left to its work at a start
left_to_work() {   # role -> success when agents.sh's own start passes it over: on call, and with nothing to go on with
  is_called "$1" || return 1
  local sid; sid=$(if [ "$MODE" = "--resume" ]; then comes_back "$1" --unfinished; else comes_back "$1"; fi)
  [ -z "$sid" ] || [ "$sid" != "$(session_of "$1")" ]
}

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
# - ONE CLOSE PER PANE, AND ONLY WHILE IT IS ITS OWN (notes/PLAN-SECOND-CLOSE.md; #1110: a ring inside the pause, a
#   second closing sentence, and the second close cleared the session the first had started): the Stop hook wrote
#   <state_dir>/closing/<pane> with this close's token (MM_CLOSE_TOKEN). It is read each second of the pause and before
#   the close; holding another close's token (a later closing sentence) or gone (board_hook: a prompt of that session,
#   a start in the pane), it stands down, said in next.log. Not read after /clear - its own /clear's start removes it -
#   and never removed here (mishmeret-architect's condition 3). A close with no token (started by hand) acts as before.
if [ "$MODE" = "--next" ]; then
  role="${2:-}"; pane="${3:-}"; how="${4:-}"
  case "$pane" in bg.*) CLOSE_IT="it runs in the background: send or clear them there (claude attach $role), end it with claude stop" ;; esac
  own_close() {
    [ -n "${MM_CLOSE_TOKEN:-}" ] || return 0
    local token="" file="$MM_STATE_DIR/closing/$pane"
    case " $MM_FENCED " in *" $role "*) file="$MM_STATE_DIR/closing/$role/$pane" ;; esac    # finish_hook.close_file
    [ -f "$file" ] && read -r closing token < "$file"
    [ "$token" = "$MM_CLOSE_TOKEN" ]
  }
  stood_down() { say "a later close, or a turn of its own after its closing sentence, took it over - nothing typed"
                 exit 0; }
  tag=$(term_tag_of "$pane" role)
  [ $? != 142 ] || { tell prompt "tmux gave no answer, so nothing was typed - finish closing it by hand, then: bash agents.sh"; exit 0; }
  [ -n "$role" ] && [ -n "$pane" ] && [ "$tag" = "$role" ] \
    || { say "pane $pane was not given to it by agents.sh - nothing typed"; board_row pane; exit 0; }
  night_going() {
    lock=$(going_run)
    [ -n "$lock" ] || return 1
    if [ -e "$(dirname "$lock")/$role.land-sent" ]; then say "the night run ($lock) asked it to finish - left to that run"
    else tell night "finished while a night run is going ($lock) - that run closes it, and it is not started again; bash agents.sh starts it"; fi
  }
  night_going && exit 0
  sleep 2
  # THE FINISH'S PAUSE (message #74; notes/PLAN-TIME-AND-CORNERS.md, items 8-10): the closing message stays on screen
  # night.finish_pause seconds (120 when absent, 0 none) before the close - none at night, which stood down above. A
  # Claude Code pane's prompt is read each second: words typed there stand it down, as words before /clear do. pi has
  # no screen read: a plain wait, its extension's close then answering "words" (in its editor) or "busy" (sent).
  # Nor is a background role's read each second: each look draws its screen again for whoever watches it
  pause="${MM_NIGHT_FINISH_PAUSE:-120}"; pi=""; { is_pi "$role" || [ "$pane" = "bg.$role" ]; } && pi=1
  [ "$pause" -gt 0 ] && say "pausing $pause s before its close, so its closing message can be read"
  i=0; while [ "$i" -lt "$pause" ]; do
    own_close || stood_down
    if [ -z "$pi" ]; then
      has=$(in_prompt)
      if [ -n "$has" ] && [ "$has" != "?" ]; then
        tell words "words are standing in its prompt - /clear not typed over them; $CLOSE_IT, then: bash agents.sh"; exit 0
      fi
    fi
    sleep 1; i=$((i + 1))
  done
  [ "$pause" -gt 0 ] && night_going && exit 0     # a night run begun within the pause closes it itself
  own_close || stood_down                          # the last read: after /clear the file is its own start's to remove
  # in the background the session that said the sentence, no other: one started since took no pane's file away. None, or
  # none read ("-"), goes on: its prompt is not found, and that is said
  case "$pane" in bg.*) case "$(role_info "$role" | cut -d' ' -f2)" in -|"${closing:-}") ;; *) stood_down ;; esac ;; esac
  if is_pi "$role"; then   # A ROLE RUN BY PI IS CLOSED BY ITS EXTENSION (notes/PLAN-PI-FIRST-CLASS.md, item 4): pi's /new
                           # cannot be sent from a script (measured), so a clear is a close and the one start below
    a=$(pi_ask "$role" close)
    case "$a" in
      sent) ;;
      words) tell words "words are standing in its editor - not closed; send or clear them and quit it there (/quit), then: bash agents.sh"; exit 0 ;;
      busy) tell busy "it is working again (a prompt came after its closing sentence) - not closed; when it is done: bash agents.sh"; exit 0 ;;
      *) tell prompt "its extension did not answer ($a) - not closed; quit it there (/quit), then: bash agents.sh"; exit 0 ;;
    esac
  else     # in the background the stop is both: nothing to clear, and no gap for a turn to begin in
    [ "$pane" = "bg.$role" ] || { typed_then "/clear" || exit 0; sleep "$MM_NIGHT_GAP"; }
    typed_then "/exit" || exit 0
  fi
  n=0; until at_shell; do
    n=$((n + 1)); [ "$n" -le 60 ] || { tell shell "cleared, but its pane is not back at its shell a minute after /exit - not started again"; exit 0; }
    sleep 1
  done
  if [ "$how" = "exit" ]; then say "cleared and exited - not started again (its sentence asked for that)"; exit 0; fi
  SESSIONS=""   # its last session is the one just exited, not one running elsewhere
  start_bounded "$pane" "$role" "$(term_tag_of "$pane" colour)" "again"
  case $? in
    0) ;;
    2) tell night "cleared and exited; a night run began meanwhile ($lock) - not started again; bash agents.sh starts it"; exit 0 ;;
    3) tell twice "finished again within ten minutes of being started here - cleared and exited, not started a second time; bash agents.sh starts it"; exit 0 ;;
    4) tell shell "cleared and exited; its start was typed, and its pane is still at its shell ${MM_START_WAIT:-15} s on - not started; bash agents.sh starts it"; exit 0 ;;
    *) tell prompt "cleared and exited; not started - $(says_why "$pane"); bash agents.sh starts it"; exit 0 ;;
  esac
  say "cleared, exited and started again in $pane"
  exit 0
fi

# THE WATCH (notes/PLAN-RELATIONSHIPS.md step 2; launchd's, every minute - agents-morning.sh --install-watch): one pass.
# Each on-call role board.py names due (`due`): a start, through the one start; or its finish - the project's
# finish-and-exit command typed into its empty prompt, after which finish_hook.py clears and exits it as for any
# finish. A night run going, it stands down (one actor on a pane).
if [ "$MODE" = "--watch" ]; then
  # IS THE HAND THERE (notes/PLAN-FENCE.md, item 7): with it down, a role with a door can write nothing. Told once,
  # till it answers again; a night run going is no reason to keep quiet
  if [ -n "$MM_HAND" ] && [ -d "$MM_STATE_DIR/doors" ] && [ ! -e "$NO_FENCE" ]; then
    if silent=$("$PY" "$HERE/hand.py" --ask 2>&1); then rm -f "$MM_STATE_DIR/hand-down-said"
    elif [ ! -e "$MM_STATE_DIR/hand-down-said" ]; then
      : > "$MM_STATE_DIR/hand-down-said"
      say "the watch: the hand does not answer: $silent"
      alert "The hand does not answer: the roles can write neither the Board nor a landing. If it stays so, in your terminal: bash agents.sh --restart --no-fence" "$MM_NICKNAME: the watch"
    fi
  fi
  # A FENCED ROLE'S FINISH (notes/PLAN-FENCE.md, item 13): its hook wrote its close file and could do no more; each file
  # is taken once (its first line is then in <role>.taken), the pane found here. A night run going: --next's to say
  for role in $MM_FENCED; do for file in "$MM_STATE_DIR/closing/$role"/*; do
    case "$file" in *.part) continue ;; esac
    [ -f "$file" ] && [ ! -L "$file" ] && ! grep -qxF -- "$(head -1 "$file")" "$MM_STATE_DIR/closing/$role.taken" 2>/dev/null || continue
    read -r _ sid pid < <(role_info "$role")
    pane=$(place_of "$role" "$pid"); [ $? != 142 ] || continue      # taken once: left for the next pass
    said=$("$PY" "$HERE/finish_hook.py" --take "$role" "$file" "$sid" "$pane" 2>&1) \
      || say "the watch: its finish was not taken: ${said##*$'\n'}"
  done; done
  role=""
  [ -z "$(going_run)" ] || exit 0
  if going_start; then say "the watch: a start of the roles is going ($STARTING) - nothing done this pass"; exit 0; fi
  gone=""     # the roles' session, when a role due a start finds none
  # board.py's own answer, held here and never read back from a file (Board #167 A; notes/PLAN-WATCH-WORDS.md)
  due=$("$PY" "$HERE/board.py" due 2>> "$MM_STATE_DIR/next.log") || { say "the watch: board.py due failed"; exit 0; }
  fresh=""     # the roles this pass starts: not rung in it, or a role is told again of the message that started it
  while IFS=$'\t' read -r role what why; do
    [ -n "$role" ] || continue            # nothing due: one empty line
    if [ "$what" = "stopped" ]; then      # told once for each such kill; its start, by new work alone, is a row of its own
      [ "$(cat "$MM_STATE_DIR/$role.stopped-said" 2>/dev/null)" = "$why" ] && continue
      echo "$why" > "$MM_STATE_DIR/$role.stopped-said"
      say "the watch: $why - not resumed again"
      alert "$role: $why - not resumed again. A new message starts it fresh, or: bash agents.sh $role" "$MM_NICKNAME: the watch"
      continue
    fi
    # A FINISH GOES ONLY TO THE PANE ITS SESSION RUNS IN (notes/PLAN-LIVE-ELSEWHERE.md; mishmeret-verifier's MEDIUM 1):
    # the pane whose shell is its claude's parent (pane_of, as the night run finds it) and tagged for it. Else it runs
    # elsewhere - its own terminal, or its pane back at its shell or holding another session: no pane made, nothing
    # typed, said and notified once a session, as the night run does (before: a pane made, a line each minute).
    # Its session read once here (pane_of's rule on that one read). Found in no pane and no session read - gone since
    # due() read it (ended, or `claude agents` failed: "absent - -") - is not elsewhere: said, nothing done, no
    # notification or mark (mishmeret-verifier's LOW 1 on be87822)
    if [ "$what" = "finish" ]; then
      read -r _ sid pid < <(role_info "$role")
      pane=$(place_of "$role" "$pid") && tag=$(term_tag_of "$pane" role)
      [ $? != 142 ] || { say "the watch: due its finish ($why), but tmux gave no answer - the next pass looks again"; continue; }
      if [ -z "$pane" ] || [ "$tag" != "$role" ]; then
        if [ "${sid:--}" = "-" ]; then say "the watch: due its finish ($why), but its session could not be read - nothing done"; continue; fi
        [ "$(cat "$MM_STATE_DIR/$role.elsewhere-said" 2>/dev/null)" = "$sid" ] && continue
        echo "$sid" > "$MM_STATE_DIR/$role.elsewhere-said"
        say "the watch: due its finish ($why), but it runs outside the pane agents.sh gave it - nothing typed; finish it where it runs"
        alert "$role: due its finish ($why), but it runs outside its pane - finish it where it runs" "$MM_NICKNAME: the watch"
        continue
      fi
    else
      is_bg "$role" || { term_has "$SESSION"; there=$?
        [ "$there" != 142 ] || { say "the watch: due a start ($why), but tmux gave no answer - nothing more done this pass"; exit 0; }
        [ "$there" = 0 ] || gone=1; }
      pane=$(pane_for_role "$role") || { say "the watch: no pane for it - nothing done"; continue; }
    fi
    if [ "$what" = "start" ]; then
      at_shell || { say "the watch: due a start ($why), but its pane is not at its shell - nothing typed"; continue; }
      start_bounded "$pane" "$role" "$(colour_of "$role")" "$why"; rc=$?
      case $rc in    # each code said (#47: a lost start said nothing)
        0) say "the watch: started in $pane ($why)"; fresh="$fresh $role" ;;
        1) say "the watch: due a start ($why), not started - $(says_why "$pane")" ;;
        2) say "the watch: due a start ($why), but a night run is going ($lock) - not started" ;;
        3) say "the watch: due a start ($why), but started here in the last ten minutes - not started" ;;
        4) say "the watch: due a start ($why), typed, but its pane is still at its shell ${MM_START_WAIT:-15} s on - the next pass tries again" ;;
        *) say "the watch: due a start ($why), not started (code $rc)" ;;
      esac
    elif [ -z "${MM_NIGHT_FINISH_EXIT_COMMAND:-}" ]; then
      say "the watch: due its finish ($why), but the config names no night.finish_exit_command - nothing typed"
    # ONCE A SESSION (mishmeret-verifier's MEDIUM 1, notes/PLAN-OWN-FINISH.md): a finish that did not end with its
    # sentence leaves the role idle and due - typed again each pass, it would be asked to finish every minute
    elif sid=$(role_info "$role" | cut -d' ' -f2); [ "$sid" != "-" ] && [ "$(cat "$MM_STATE_DIR/$role.finish-typed" 2>/dev/null)" = "$sid" ]; then
      say "the watch: due its finish ($why), but it was typed in this session already - not typed again"
    # typed only into an empty prompt - a pi role's sent by its extension, idle with its editor empty (type_to); words
    # standing there, no prompt found, or a pi role busy: the next pass looks again
    elif ! not=$(type_to "$role" "$MM_NIGHT_FINISH_EXIT_COMMAND"); then
      if [ "$not" = words ]; then say "the watch: due its finish ($why), but its prompt is not empty - nothing typed"
      else say "the watch: due its finish ($why), but it was not typed ($not) - the next pass looks again"; fi
    else
      echo "$sid" > "$MM_STATE_DIR/$role.finish-typed" && say "the watch: its finish typed ($why)"
    fi
  done < <(printf '%s\n' "$due")
  # THE REVIEWER IS TOLD (the architect's 17): the session was gone, and what each role of it does now
  role=""
  if [ -n "$gone" ] && term_has "$SESSION"; then
    on=""; new=""; left=""
    for r in $ROLES; do
      case " $fresh " in
        *" $r "*) case " $WENT_ON " in *" $r "*) on="$on $r" ;; *) new="$new $r" ;; esac ;;
        *) [ "$(session_of "$r")" = "live" ] || left="$left $r" ;;
      esac
    done
    told="the roles' session was gone and is made again - resumed:${on:- none}; started fresh:${new:- none}; not started:${left:- none}"
    say "the watch: $told"
    alert "$told. To start the rest: bash agents.sh" "$MM_NICKNAME: the watch"
  fi
  # THE RING (notes/PLAN-PI-FIRST-CLASS.md, item 7; mishmeret-architect's conditions 15-17): a running, idle role is
  # told of each Board message or answer to it - every one since #124, the one doorbell - once for each wake
  # (`board.py rings`; a ring row names the wake it rang, skipped in that session). Typed only in its own pane, into an
  # empty prompt (type_to); not typed, the next pass looks again. A role outside its pane gets it at its next turn or
  # start. rings.txt is touched only when board.py succeeds: its age is the guard's sign that the watch rings
  # (board.ringing(); the architect's condition 6), and nothing reads its text
  role=""
  rings=$("$PY" "$HERE/board.py" rings 2>> "$MM_STATE_DIR/next.log") \
    || { say "the watch: board.py rings failed"; exit 0; }
  touch "$MM_STATE_DIR/rings.txt"
  while IFS=$'\t' read -r role what words; do
    [ -n "$role" ] || continue            # nothing to ring
    case " $fresh " in *" $role "*) continue ;; esac
    read -r _ sid pid < <(role_info "$role")
    pane=$(place_of "$role" "$pid")
    if [ -z "$pane" ] || [ "$(term_tag_of "$pane" role)" != "$role" ]; then continue; fi
    if not=$(type_to "$role" "$words"); then
      "$PY" "$HERE/board.py" ring --role "$role" --session "$sid" --what "$what" >/dev/null 2>&1 \
        || say "the watch: its ring's Board row could not be written"
      say "the watch: rang it ($what)"
    else say "the watch: a ring due ($what), not typed ($not) - the next pass looks again"; fi
  done < <(printf '%s\n' "$rings")
  exit 0
fi

# A ROLE STARTED BY NAME (`bash agents.sh ROLE`; the reviewer's Q4 - the page's Start runs it too): in its pane, through
# the one start
if [ -n "$MODE" ] && [ "${MODE#--}" = "$MODE" ]; then
  case " $ROLES " in *" $MODE "*) ;; *) echo "agents.sh: $MODE is not a role with a pane: one of $ROLES" >&2; exit 2 ;; esac
  role="$MODE"
  going_start && { echo "agents.sh: a start of the roles is going ($STARTING) - $role not started" >&2; exit 1; }
  pane=$(pane_for_role "$role") || { echo "agents.sh: no pane for $role: tmux gave no answer, or made none - not started" >&2; exit 1; }
  at_shell || { echo "agents.sh: $role's pane is not at its shell - nothing typed" >&2; exit 1; }
  start_bounded "$pane" "$role" "$(colour_of "$role")" "by hand"
  case $? in
    0) echo "$role: started in $pane"; exit 0 ;;
    2) echo "$role: a night run is going ($lock) - not started" >&2; exit 1 ;;
    3) echo "$role: started here in the last ten minutes - not started again" >&2; exit 1 ;;
    4) echo "$role: its start was typed in $pane, and the pane is still at its shell ${MM_START_WAIT:-15} s on - not started" >&2; exit 1 ;;
    *) case "$pane" in bg.*) ;; *) echo "$role: not started - its pane $pane says why" >&2 ;; esac   # said_at's is the why
       exit 1 ;;
  esac
fi

n=0
until take_start; do      # the watch's, seconds long
  n=$((n + 1)); [ "$n" -le 45 ] || { echo "agents.sh: another start of the roles is going ($STARTING) - nothing started" >&2; exit 1; }
  sleep 1
done
term_has "$SESSION"; there=$?
[ "$there" != 142 ] || { echo "agents.sh: tmux gave no answer - nothing started or stopped" >&2; exit 1; }
if [ "$MODE" = "--restart" ]; then
  for role in ${MM_BACKGROUND:-}; do     # no pane holds them, so the kill below does not end them
    [ "$(role_info "$role")" = "absent - -" ] || term_send "bg.$role" /exit
  done
fi
if [ "$there" = 0 ]; then
  if [ "${1:-}" = "--restart" ]; then
    term_kill "$SESSION"
  else
    # A ROLE WHOSE PANE IS BACK AT ITS SHELL IS STARTED AGAIN IN IT (the reviewer, 2026-10-10: "it opened all the panes but
    # i had to manually start each agent" - the night run had closed the roles and left the session and its panes)
    started=""; list=$(term_list "$SESSION")
    [ -n "$list" ] || echo "agents.sh: tmux did not list the panes, so no role was looked at or started - bash agents.sh again" >&2
    while read -r pane role cmd; do
      case " $ROLES " in *" $role "*) ;; *) continue ;; esac     # a pane's tag that is no role's: left alone
      if is_bg "$role"; then              # its pane is a view, given again when it was left; the role by itself
        case "$cmd" in zsh|-zsh|bash|-bash|sh|-sh) view_in "$pane" "$role" "$(colour_of "$role")" ;; esac
        bg_up "$role" "$(colour_of "$role")" && started="$started $role"
        continue
      fi
      left_to_work "$role" && continue    # on call: its work starts it (the watch), or `bash agents.sh ROLE`
      case "$cmd" in
        zsh|-zsh|bash|-bash|sh|-sh) start_role "$pane" "$role" "$(term_tag_of "$pane" colour)" && started="$started $role" ;;
      esac
    done < <(printf '%s\n' "$list")
    if [ -n "$started" ]; then echo "The roles' session '$SESSION' is already running - started again:$started. Attaching."
    elif [ -n "$list" ]; then echo "The roles' session '$SESSION' is already running, every role in it - attaching. To stop it and start again: bash agents.sh --restart"; fi
    load_tmux_conf
    release_start      # before the attach, which keeps this process id for hours and runs no EXIT trap
    term_attach "$SESSION"
  fi
fi
# THE LIST READ AGAIN AFTER A RESTART'S KILL (notes/PLAN-BACKGROUND.md, item 8): SESSIONS was read before it, so each role
# that had been running read "still running elsewhere" and was not started. Ten seconds for them to leave the list; a
# role still on it then runs elsewhere, and is left
if [ "$MODE" = "--restart" ]; then
  # what ended by now was ended to start anew: no kill (board.py, killed). Before the wait, which can end this script
  touch "$MM_STATE_DIR/restarted"
  n=0
  while :; do
    SESSIONS=$("$PY" "$HERE/role_sessions.py" $ROLES) || {
      echo "agents.sh: stopped, but the running sessions could not be read again - nothing started. Once that is fixed: bash agents.sh" >&2; exit 1; }
    case "$SESSIONS" in *$'\tlive\t'*) ;; *) break ;; esac
    n=$((n + 1)); [ "$n" -le 10 ] || {
      echo "agents.sh: still running ten seconds after the stop, each left as it is, with its old config:$(
        printf '%s\n' "$SESSIONS" | awk -F'\t' '$2 == "live" {printf " %s", $1}'). End it, then: bash agents.sh" >&2; break; }
    sleep 1
  done
fi

lay_out || exit 1
for role in $ROLES; do          # in the config's order (MM_ROLES)
  if is_bg "$role"; then bg_up "$role" "$(colour_of "$role")"
  elif ! left_to_work "$role"; then start_role "$(pane_for "$role")" "$role" "$(colour_of "$role")"; fi
done
term_focus "$(pane_for "$MM_OPERATOR_ROLE")"
release_start          # before the attach, which keeps this process id for hours and runs no EXIT trap
term_attach "$SESSION"
