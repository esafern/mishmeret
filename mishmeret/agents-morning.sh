#!/bin/bash
# agents-morning.sh - the morning restart of the project's role sessions, run by the reviewer when they decide (the
# reviewer, 2026-10-06: "option (b) but tell me to do it and give me the script that makes it easy and waits for
# everyone to idle if my morning connection kicked agents into action"; then "I don't care if the script types /land
# in the agent's windows as long as I decide when to run it").
#
#   bash agents-morning.sh
#
# A SESSION FINISHES; A CHANGE LANDS (the reviewer, 2026-11-10, the first project's Board #183: "confusion btw [between]
# landing a change and a session"). What is typed to end a session is the project's own command, from its config:
# night.finish_command here, night.finish_exit_command in the night run. The words quoted below are as they were said.
#
# It
#   1. waits until all the roles are idle - a role reconnecting in the morning may be busy for a while; when none of
#      them is running (after a restart of the Mac), it starts them with `bash agents.sh` and goes no further;
#   2. on your "yes", types the finish command into every pane but the operator's, runs `claude update` while they
#      finish, waits until all are idle, then types it into the operator's. A role that finishes is cleared, exited and
#      started again in its pane - on the updated Claude Code - by the project's Stop hook (finish_hook.py, which
#      starts `agents.sh --next`), not by this run;
#   3. names each role still in the session it had: it did not finish, or - its pane saying it is ready to clear - the
#      project's settings do not name the Stop hook (girsa-architect, 2026-11-10: a check, not a second path; the old
#      step 3, `agents.sh --restart`, would end the sessions the hook had just started).
# Ctrl-C at any point stops it; nothing is typed without your "yes".
#
#   bash agents-morning.sh --install-reminder   an alert at 06:00, Sunday to Thursday, saying to run this; it stays
#                                               on screen until OK is clicked (the reviewer: "it should wait for a dismissal")
#   bash agents-morning.sh --remove-reminder    removes it (the reviewer, 2026-10-06: "can you schedule the morning
#                                               macos job to remind me"). The reminder only notifies; it runs nothing.
#
# THE NIGHT RUN, in place of the morning /land (the reviewer, 2026-10-08: "for night schedule - check every 1/2 hour
# after 6 PM - if i am idle, check the agents that have been idle for 15 minutes, and land;clear;exit them. cont until
# all are closed. then update claude and wait for a 'go' input from me in the morning to start them all up"; a /land
# in the morning had cost about 2 million input tokens on caches gone cold overnight):
#
#   bash agents-morning.sh --install-night      launchd starts the night run at 18:00 every day; removes the 06:00
#                                               reminder (it names this morning run; after a night run the roles
#                                               are started with `bash agents.sh`)
#   bash agents-morning.sh --remove-night       removes it
#   bash agents-morning.sh --install-watch      launchd runs the project's `agents.sh --watch` every minute: the on-call
#                                               roles (the config's `on_call`) started by their work, finished idle
#   bash agents-morning.sh --remove-watch       removes it
#   bash agents-morning.sh --install-cpu-watch  launchd runs the project's `agents.sh --cpu-watch` every minute: the
#                                               machine's one CPU watch (notes/PLAN-CPU-WATCH.md), only where the
#                                               config names it (`cpu_watch`)
#   bash agents-morning.sh --remove-cpu-watch   removes it
#   bash agents-morning.sh --install-hand       launchd keeps the project's `agents.sh --hand` running: it writes the
#                                               Board and lands for the roles of the config's `fence.hand`
#   bash agents-morning.sh --remove-hand        removes it
#   bash agents-morning.sh --night              the night run itself, now (launchd's command)
#   MISHMERET_NIGHT_DRY_RUN=1 bash agents-morning.sh --night   says what it would type, types nothing, ends after one check
#   bash agents-morning.sh --skip-tonight       tonight's run does nothing; the job stays loaded (the reviewer, 2026-10-21:
#                                               "a clean way to tell it not to run w/o turning it off")
#   bash agents-morning.sh --skip               every run does nothing until --resume
#   bash agents-morning.sh --resume             removes both
#
# Every half hour: when you have touched neither keyboard nor mouse for 15 minutes, each role that is idle, whose
# last turn was 15 minutes ago or more AND WHOSE CONTEXT IS OVER 200,000 TOKENS (the config's night.context_limit; the Board #11,
# D4, and #31) is sent the finish-and-exit command - one under it is sent it too and then kept running, never cleared;
# once it is idle again and its pane says it is "ready to clear", /clear and /exit. A role that finishes without saying
# so is asked once to report back; one that still does not, or that stops to ask you something, is left open and named
# in a notification - nothing is cleared that did not say it was ready. While roles are finishing it looks every minute.
# When every role is closed, kept running or left open: if any was closed, `claude update`; then the run ends. NOTHING
# IS STARTED AGAIN, AND NO ALERT WAITS (the reviewer, 2026-11-10: "in the even [evening] after I'm idle I want the
# night run to exit and not restart"; until then an alert's "Go" started the closed roles): `bash agents.sh` starts
# each closed role in its pane when you are back. The Mac is kept awake until the run ends (caffeinate).
# Its log: <the config's state_dir>/night/<date>/log.txt.
# WHILE A RUN IS GOING IT ALONE CLEARS AND EXITS (girsa-architect, 2026-11-10: one actor on a pane): `agents.sh --next`,
# the day's, stands down for the run's lock (<its folder>/.running, holding the run's process id), so a role that
# finishes by itself in the evening is closed by this run and not started again.
# Since the Board #12 (2026-10-11): started by hand from a terminal, it does not wait for you to be idle; a role whose
# last message says it is ready to clear, quiet two minutes, is cleared and closed at once (busy or idle, any context);
# and a role whose only running task is a Board wait (`board.py wait`) counts as idle.
# A ROLE WAITING FOR ANOTHER ROLE'S WORK IS NOT IDLE (the reviewer, 2026-10-11: "night run should not have told the ver to
# land when it had work to do. it should not have been idle."): a role whose Board corner says it is waiting for a role
# still running - not kept, left open or closed by this run - is not sent the command; it is looked at again next pass.
# A role whose transcript holds no assistant turn (its pane cleared by hand, holding only the /clear) is never sent
# the command: it is sent /exit and counted closed (2026-11-04).

set -u
# the clone, the roles, the transcripts and the pane lookup (the project's config): agents-lib.sh, shared with
# agents.sh - which step 1 starts when no role is running, in the same clone (MISHMERET_CONFIG is exported there)
. "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/agents-lib.sh"
LABEL="$MM_LAUNCHD_PREFIX.agents-morning-reminder"
PLIST="$HOME/Library/LaunchAgents/$LABEL.plist"

if [ "${1:-}" = "--install-reminder" ]; then
  mkdir -p "$HOME/Library/LaunchAgents"
  days=""; for d in 0 1 2 3 4; do   # launchd's weekdays: 0 Sunday ... 4 Thursday
    days="$days<dict><key>Weekday</key><integer>$d</integer><key>Hour</key><integer>6</integer><key>Minute</key><integer>0</integer></dict>"
  done
  cat > "$PLIST" <<PLIST_END
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key><string>$LABEL</string>
  <key>ProgramArguments</key><array>
    <string>/usr/bin/osascript</string><string>-e</string>
    <string>beep</string><string>-e</string>
    <string>display alert "$MM_NICKNAME: the agents' morning restart" message "Run, from a window outside tmux:  bash ${DIR/#$HOME/~}/agents-morning.sh" buttons {"OK"} default button "OK"</string>
  </array>
  <key>StartCalendarInterval</key><array>$days</array>
  <key>StandardErrorPath</key><string>$MM_STATE_DIR/morning-reminder.err</string>
</dict>
</plist>
PLIST_END
  launchctl bootout "gui/$(id -u)/$LABEL" 2>/dev/null
  launchctl bootstrap "gui/$(id -u)" "$PLIST" && echo "Reminder installed: 06:00, Sunday to Thursday ($PLIST)."
  exit $?
fi
if [ "${1:-}" = "--remove-reminder" ]; then
  launchctl bootout "gui/$(id -u)/$LABEL" 2>/dev/null; rm -f "$PLIST"; echo "Reminder removed."; exit 0
fi

# ---- THE NIGHT RUN (described at the top) ----
NIGHT_LABEL="$MM_LAUNCHD_PREFIX.agents-night"
NIGHT_PLIST="$HOME/Library/LaunchAgents/$NIGHT_LABEL.plist"
CHECK_EVERY=$MM_NIGHT_CHECK_EVERY    # seconds between looks
YOU_IDLE=$MM_NIGHT_YOU_IDLE           # you: no keyboard or mouse for this long
ROLE_IDLE=$MM_NIGHT_ROLE_IDLE         # a role: idle, its last turn this long ago
FINISH=${MM_NIGHT_FINISH_COMMAND:-}             # the morning run types it: the role is started again in its pane
FINISH_EXIT=${MM_NIGHT_FINISH_EXIT_COMMAND:-}   # the night run types it: nothing is started again
# each is the project's, and optional in its config: the run that would type one it does not name stops here
need_command() {   # the command, its config key
  [ -n "$1" ] || { echo "$(basename "$0"): the project's config names no night.$2 - nothing to type; nothing done" >&2; exit 1; }
}
FINISHED_QUIET=$MM_NIGHT_LANDED_QUIET           # after the command: idle this long before its pane is read (the key's old name)
ASK_READY="Has this session finished every step of $FINISH_EXIT? If it has, end with the closing sentence that command asks for. If it has not, finish its steps first."   # never the phrase itself: the pane is read for it
# A CLOSING SENTENCE ON A LINE OF ITS OWN in the pane (either one: role_usage.py's CLOSING), the reply's bullet or
# emphasis allowed - never the phrase inside a line (girsa-verifier, 2026-10-11: "not ready to clear yet" matched the
# loose pattern). The pane's form of role_usage.closing's rule, for text tmux captured.
READY_LINE='^[[:space:]]*(⏺|●)?[[:space:]]*[*_`]*The session is ready to clear( and exit)?\.[*_`]*[[:space:]]*$'
POLL=$MM_NIGHT_POLL                    # while a role finishes
# A ROLE IS CLOSED ONLY WHEN ITS CONTEXT DEGRADES, NOT EVERY NIGHT (the reviewer, the Board #11, 2026-10-10: "A - All five",
# D4: "a role restarts only when its context degrades"): measured as the context its last turn carried, from its
# transcript. Over this many tokens it lands and is closed; UNDER IT, IT LANDS BUT IS NOT CLEARED (the reviewer, the
# Board #31, 2026-10-13: "c lower the limit to 200k so most times roles will be closed. if less than that - just land
# but not clear" - at 500,000 the operator was kept at 486,593 tokens, unlanded). A context that cannot be read is
# finished and kept too (A WRONG VALUE IS WORSE THAN A "?": never closed on a guess).
CONTEXT_LIMIT=$MM_NIGHT_CONTEXT_LIMIT
GAP=$MM_NIGHT_GAP                       # between /clear and /exit
DRY="${MISHMERET_NIGHT_DRY_RUN:-}"

if [ "${1:-}" = "--install-night" ]; then
  mkdir -p "$HOME/Library/LaunchAgents" "$MM_STATE_DIR/night"
  cat > "$NIGHT_PLIST" <<PLIST_END
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key><string>$NIGHT_LABEL</string>
  <key>ProgramArguments</key><array>
    <string>/bin/bash</string><string>$DIR/agents-morning.sh</string><string>--night</string>
  </array>
  <key>EnvironmentVariables</key><dict>
    <key>PATH</key><string>$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin</string>
  </dict>
  <key>StartCalendarInterval</key><dict><key>Hour</key><integer>18</integer><key>Minute</key><integer>0</integer></dict>
  <key>StandardOutPath</key><string>$MM_STATE_DIR/night/launchd.out</string>
  <key>StandardErrorPath</key><string>$MM_STATE_DIR/night/launchd.err</string>
</dict>
</plist>
PLIST_END
  launchctl bootout "gui/$(id -u)/$NIGHT_LABEL" 2>/dev/null
  launchctl bootstrap "gui/$(id -u)" "$NIGHT_PLIST" || exit 1
  echo "Night run installed: 18:00 every day ($NIGHT_PLIST)."
  if [ -e "$PLIST" ]; then
    launchctl bootout "gui/$(id -u)/$LABEL" 2>/dev/null; rm -f "$PLIST"
    echo "The 06:00 reminder removed: after a night run, bash agents.sh starts the closed roles."
  fi
  exit 0
fi
if [ "${1:-}" = "--remove-night" ]; then
  launchctl bootout "gui/$(id -u)/$NIGHT_LABEL" 2>/dev/null; rm -f "$NIGHT_PLIST"; echo "Night run removed."; exit 0
fi

# ---- THE WATCH (notes/PLAN-RELATIONSHIPS.md step 2): the project's `agents.sh --watch` every minute, at any hour (the
# reviewer's Q2) - it starts each on-call role its work has come for, and finishes each idle its limit; while a night
# run is going it stands down. Through the project's own agents.sh, which names its config and pinned commit.
WATCH_LABEL="$MM_LAUNCHD_PREFIX.agents-watch"
WATCH_PLIST="$HOME/Library/LaunchAgents/$WATCH_LABEL.plist"
if [ "${1:-}" = "--install-watch" ]; then
  mkdir -p "$HOME/Library/LaunchAgents" "$MM_STATE_DIR"
  cat > "$WATCH_PLIST" <<PLIST_END
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key><string>$WATCH_LABEL</string>
  <key>ProgramArguments</key><array>
    <string>/bin/bash</string><string>$DIR/agents.sh</string><string>--watch</string>
  </array>
  <key>EnvironmentVariables</key><dict>
    <key>PATH</key><string>$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin</string>
  </dict>
  <key>StartInterval</key><integer>60</integer>
  <key>StandardOutPath</key><string>$MM_STATE_DIR/watch.out</string>
  <key>StandardErrorPath</key><string>$MM_STATE_DIR/watch.err</string>
</dict>
</plist>
PLIST_END
  launchctl bootout "gui/$(id -u)/$WATCH_LABEL" 2>/dev/null
  launchctl bootstrap "gui/$(id -u)" "$WATCH_PLIST" || exit 1
  echo "The watch installed: every minute ($WATCH_PLIST); what it does is in $MM_STATE_DIR/next.log."
  exit 0
fi
if [ "${1:-}" = "--remove-watch" ]; then
  launchctl bootout "gui/$(id -u)/$WATCH_LABEL" 2>/dev/null; rm -f "$WATCH_PLIST"; echo "The watch removed."; exit 0
fi

# ---- THE CPU WATCH (notes/PLAN-CPU-WATCH.md): one CPU reading every minute, at any hour, through the project's own
# agents.sh (its shim: each run the pinned commit's cpu_watch.py). One machine runs one: only a project whose config
# names it (`cpu_watch`) installs it.
CPU_LABEL="$MM_LAUNCHD_PREFIX.cpu-watch"
CPU_PLIST="$HOME/Library/LaunchAgents/$CPU_LABEL.plist"
if [ "${1:-}" = "--install-cpu-watch" ]; then
  "$PY" "$HERE/cpu_watch.py" --check || exit 1
  mkdir -p "$HOME/Library/LaunchAgents" "$MM_STATE_DIR"
  cat > "$CPU_PLIST" <<PLIST_END
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key><string>$CPU_LABEL</string>
  <key>ProgramArguments</key><array>
    <string>/bin/bash</string><string>$DIR/agents.sh</string><string>--cpu-watch</string>
  </array>
  <key>EnvironmentVariables</key><dict>
    <key>PATH</key><string>$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin</string>
  </dict>
  <key>StartInterval</key><integer>60</integer>
  <key>StandardOutPath</key><string>$MM_STATE_DIR/cpu-watch.out</string>
  <key>StandardErrorPath</key><string>$MM_STATE_DIR/cpu-watch.err</string>
</dict>
</plist>
PLIST_END
  launchctl bootout "gui/$(id -u)/$CPU_LABEL" 2>/dev/null
  launchctl bootstrap "gui/$(id -u)" "$CPU_PLIST" || exit 1
  # its state named by the pin's own script: the guard refuses `agents.sh` in a session, in every form (Board #136 A)
  echo "The CPU watch installed: a reading every minute ($CPU_PLIST); its state:"
  echo "  MISHMERET_CONFIG=$MISHMERET_CONFIG $PY $HERE/cpu_watch.py --status"
  exit 0
fi
if [ "${1:-}" = "--remove-cpu-watch" ]; then
  launchctl bootout "gui/$(id -u)/$CPU_LABEL" 2>/dev/null; rm -f "$CPU_PLIST"; echo "The CPU watch removed."; exit 0
fi

# ---- THE HAND (notes/PLAN-FENCE.md, piece 1): hand.py kept running, through the project's own agents.sh, so each start
# is the pinned commit's. It ends itself for a new pin that passes its check, and launchd starts that one.
HAND_LABEL="$MM_LAUNCHD_PREFIX.hand"
HAND_PLIST="$HOME/Library/LaunchAgents/$HAND_LABEL.plist"
if [ "${1:-}" = "--install-hand" ]; then
  [ -n "$MM_HAND" ] || { echo "$(basename "$0"): the config gives no role a door (fence.hand) - nothing to install" >&2; exit 1; }
  "$PY" "$HERE/hand.py" --check || exit 1
  mkdir -p "$HOME/Library/LaunchAgents" "$MM_STATE_DIR"
  cat > "$HAND_PLIST" <<PLIST_END
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key><string>$HAND_LABEL</string>
  <key>ProgramArguments</key><array>
    <string>/bin/bash</string><string>$DIR/agents.sh</string><string>--hand</string>
  </array>
  <key>EnvironmentVariables</key><dict>
    <key>PATH</key><string>$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin</string>
  </dict>
  <key>RunAtLoad</key><true/>
  <key>KeepAlive</key><true/>
  <key>StandardOutPath</key><string>$MM_STATE_DIR/hand.out</string>
  <key>StandardErrorPath</key><string>$MM_STATE_DIR/hand.err</string>
</dict>
</plist>
PLIST_END
  launchctl bootout "gui/$(id -u)/$HAND_LABEL" 2>/dev/null
  launchctl bootstrap "gui/$(id -u)" "$HAND_PLIST" || exit 1
  echo "The hand installed ($HAND_PLIST), for: $MM_HAND. What it does is in $MM_STATE_DIR/hand.out."
  exit 0
fi
if [ "${1:-}" = "--remove-hand" ]; then
  launchctl bootout "gui/$(id -u)/$HAND_LABEL" 2>/dev/null; rm -f "$HAND_PLIST"
  rm -f "$MM_STATE_DIR"/doors/*.sock; rmdir "$MM_STATE_DIR/doors" 2>/dev/null     # a later start gives no door
  echo "The hand removed. A role that runs with a door can write nothing until it is started again: bash agents.sh --restart"; exit 0
fi

SKIP_DIR="$MM_STATE_DIR/night"
# the file that holds the run started on date $1, if any; read at the start and at every look (girsa-verifier's LOW on
# 7ba22ad8: a run going since 18:00 kept landing and clearing after --skip-tonight said it would do nothing)
skip_file() { local f; for f in "$SKIP_DIR/skip" "$SKIP_DIR/skip-$1"; do [ -e "$f" ] && { echo "$f"; return 0; }; done; return 1; }
if [ "${1:-}" = "--skip-tonight" ]; then
  mkdir -p "$SKIP_DIR" && touch "$SKIP_DIR/skip-$(date +%F)" || exit 1
  # A RUN GOING SINCE AN EARLIER EVENING (typed after midnight; girsa-verifier): its own date's file holds it too
  for going in "$SKIP_DIR"/????-??-??/.running; do
    [ -d "$going" ] || continue; d=$(basename "$(dirname "$going")"); touch "$SKIP_DIR/skip-$d"
    [ "$d" = "$(date +%F)" ] || echo "The night run going since $d 18:00 stops at its next look."
  done
  echo "The night run of $(date +%F) will do nothing - one already going stops at its next look; the job stays loaded."
  echo "Undo: bash agents-morning.sh --resume"; exit 0
fi
if [ "${1:-}" = "--skip" ]; then
  mkdir -p "$SKIP_DIR" && touch "$SKIP_DIR/skip" || exit 1
  echo "Every night run will do nothing - one already going stops at its next look; the job stays loaded."
  echo "Undo: bash agents-morning.sh --resume"; exit 0
fi
if [ "${1:-}" = "--resume" ]; then
  rm -f "$SKIP_DIR/skip" "$SKIP_DIR"/skip-????-??-??; echo "The night run runs again from tonight."; exit 0
fi

if [ "${1:-}" = "--night" ]; then
  need_command "$FINISH_EXIT" finish_exit_command
  [ -n "$DRY" ] || only_its_own || exit 1
  # A RUN HELD BY --skip OR --skip-tonight ends before it looks at anything; one already going, at its next look
  RUN_DATE=$(date +%F)
  if f=$(skip_file "$RUN_DATE"); then
    mkdir -p "$SKIP_DIR"; echo "$(date '+%F %H:%M:%S') skipped: $f" >> "$SKIP_DIR/skipped.log"
    [ -z "$DRY" ] || echo "skipped: $f"
    exit 0
  fi
  if [ -n "$DRY" ]; then NIGHT="$MM_STATE_DIR/night/dry-$(date +%F-%H%M%S)"; else NIGHT="$MM_STATE_DIR/night/$(date +%F)"; fi
  mkdir -p "$NIGHT"
  say() { echo "$(date '+%F %H:%M:%S') $*" >> "$NIGHT/log.txt"; [ -z "$DRY" ] || echo "$*"; }
  notify() {
    say "told you: $*"
    [ -n "$DRY" ] || alert "$*" "$MM_NICKNAME: the night run"     # agents-lib.sh
  }
  type_in() {   # pane text
    if [ -n "$DRY" ]; then say "(dry run) would type $2 into $1"; else term_send "$1" "$2"; fi
  }
  no_answer() { say "$r: tmux gave no answer - looked at again next pass"; }     # cut at its limit (term.sh, limited)
  # A ROLE RUN BY PI ($r, the loop's role) IS ASKED THROUGH ITS EXTENSION (notes/PLAN-PI-FIRST-CLASS.md, item 4): nothing
  # typed into its pane; an answer but "sent" is said, and the role looked at again next pass
  pi_said() {   # what -> 0 when the extension took it; else said, and 1
    local a; a=$(pi_ask "$r" "$@")
    [ "$a" = sent ] && return 0
    say "$r: its extension did not take the $1 ($a) - looked at again next pass"; return 1
  }
  ask_in() {    # pane text -> typed, or sent to a pi role; 1 when a pi role's extension did not take it, or a background
                # role's prompt holds words or was not found: said once, left open for you; its finish command is tried
                # again next pass, the ask to report back is not
    if is_pi "$r"; then
      if [ -n "$DRY" ]; then say "(dry run) would send $2 to $r's extension"; return 0; fi
      pi_said command "$2"
    elif [ "$1" = "bg.$r" ]; then
      if type_in "$1" "$2"; then      # left open before, it was not counted: the run waits for it again
        [ ! -e "$NIGHT/$r.left" ] || { rm -f "$NIGHT/$r.left"; pending=$((pending + 1)); }
        return 0
      fi
      [ -e "$NIGHT/$r.left" ] || notify "$r: $2 not typed - words are standing in its prompt, or none was found; left open for you"
      touch "$NIGHT/$r.left"; return 1
    elif ! type_in "$1" "$2"; then      # its words may stand there with no Enter: typed again, they would be doubled
      notify "$r: $2 not typed - the terminal did not take it; left open for you"
      touch "$NIGHT/$r.left" "$NIGHT/$r.land-sent"; return 1
    fi
  }
  close_in() {  # pane -> Claude Code's /clear and /exit, or a pi role closed by its extension; 1 when it did not take it
    if is_pi "$r"; then
      if [ -n "$DRY" ]; then say "(dry run) would ask $r's extension to close it"; return 0; fi
      pi_said close || return 1
    elif [ "$1" = "bg.$r" ]; then     # one stop, which cuts a turn that /clear would wait for: idle, looked at again
      [ "$(role_state "$r")" = idle ] || { say "$r: at work again - looked at again next pass"; return 1; }
      type_in "$1" "/exit"
    else { type_in "$1" "/clear" && sleep "$GAP" && type_in "$1" "/exit"; } || { no_answer; return 1; }; fi
    sleep "$GAP"
  }
  you_idle() { ioreg -c IOHIDSystem | awk '/HIDIdleTime/ {print int($NF / 1000000000); exit}'; }
  # A pi session's reads come from its presence (role_sessions.py --pi): it has no Claude Code transcript
  quiet_for() {   # sessionId, role -> seconds since its transcript last changed (its last turn); 0 when not found
    local f; f=$(transcript_of "$1" "$2")
    if [ -n "$f" ]; then echo $(( $(date +%s) - $(stat -f %m "$f") ))
    else "$PY" "$HERE/role_sessions.py" --pi "$1" quiet 2>/dev/null || echo 0; fi
  }
  context_of() {   # sessionId, role -> the tokens its last turn carried (input, cache read and written), or 0
    local f; f=$(transcript_of "$1" "$2")
    [ -n "$f" ] || { "$PY" "$HERE/role_sessions.py" --pi "$1" context 2>/dev/null || echo 0; return; }
    "$PY" "$HERE/role_usage.py" context "$f" 2>/dev/null || echo 0   # a notice's zeros passed over (role_usage.last_call)
  }
  # A BOARD WAIT IS NOT WORK (the reviewer, 2026-10-11, Board #12: the steward's background `board.py wait` on its open
  # Board questions kept it "busy" all night - a running background task makes `claude agents` say busy - so the run
  # never found it idle). A role's pid -> success when each Bash shell it runs is a Board wait and nothing else, and
  # there is at least one; its own helpers (caffeinate) are not tasks. Combined below with ROLE_IDLE's quiet transcript.
  only_board_waits() {
    local c g n=0
    for c in $(pgrep -P "$1" 2>/dev/null); do
      case "$(ps -o comm= -p "$c" 2>/dev/null)" in *bash) ;; *) continue ;; esac
      g=$(pgrep -P "$c" 2>/dev/null); [ -n "$g" ] || return 1
      for c in $g; do ps -ww -o command= -p "$c" 2>/dev/null | grep -qE 'board\.py wait [0-9]+$' || return 1; done
      n=$((n + 1))
    done
    [ "$n" -gt 0 ]
  }
  # FINISHED UNDER THE LIMIT (the Board #31): its finish is done, so it is kept running - not cleared - and stays kept
  # (`landed-kept`) until someone works with it again. The marks' file names are as they were.
  keep_landed() {
    say "$1: finished, context under ${CONTEXT_LIMIT} - kept running, not cleared"
    rm -f "$NIGHT/$1.land-sent" "$NIGHT/$1.land-only" "$NIGHT/$1.asked"; touch "$NIGHT/$1.kept" "$NIGHT/$1.landed-kept"
  }
  # STARTED BY HAND, IT DOES NOT WAIT FOR YOU TO BE IDLE (the reviewer, 2026-10-11, Board #12: "If I start any of the
  # agents scripts, don't wait for me to be idle"): launchd gives the run no terminal; one means you started it.
  BY_HAND=""
  if [ -t 0 ] || [ -t 1 ]; then BY_HAND=1; YOU_IDLE=0; fi
  # THE RUN'S LOCK HOLDS ITS PROCESS ID (girsa-architect, 2026-11-10: a lock left by a kill or a restart of the Mac
  # would keep `agents.sh --next` standing down every day after, nothing said): a lock whose run is gone is no lock
  # (agents-lib.sh, run_going), for the day's script and for the next night's run
  if ! mkdir "$NIGHT/.running" 2>/dev/null; then
    if run_going "$NIGHT/.running"; then say "another night run is going - this one stops"; exit 0; fi
    say "a lock left by a run that is gone ($NIGHT/.running) - this run takes it"
  fi
  echo $$ > "$NIGHT/.running/pid"
  trap 'rm -rf "$NIGHT/.running"' EXIT
  cafe=""
  if [ -z "$DRY" ]; then caffeinate -i -w $$ & cafe=$!; fi
  say "night run started${BY_HAND:+ by hand - not waiting for you to be idle}"
  while :; do
    # held: no more roles sent the command or cleared, but the night's end still runs - its count and `claude update` (girsa-verifier)
    if f=$(skip_file "$RUN_DATE"); then say "held by $f - no more roles sent $FINISH_EXIT or cleared; a role already sent it finishes"; break; fi
    open=0; landing=0; pending=0; you=$(you_idle)
    for r in $ROLES; do
      info=$(role_info "$r"); st=${info%% *}; rest=${info#* }; sid=${rest%% *}; pid=${rest#* }
      # AN UNREAD LIST TELLS NOTHING OF THE ROLE (notes/PLAN-ONE-LIVE-READER.md; mishmeret-verifier's LOW 1): neither
      # closed nor running again - said once a night, looked at again next pass
      if [ "$st" = "unknown" ]; then
        [ -e "$NIGHT/$r.unknown-said" ] || { say "$r: its session could not be read (claude agents) - looked at again next pass"; touch "$NIGHT/$r.unknown-said"; }
        pending=$((pending + 1)); continue
      fi
      if [ "$st" = "absent" ]; then
        # WHO CLOSED IT, AND EACH ROLE COUNTED ONCE (2026-10-11: three roles kept running, then closed outside the run,
        # were counted both ways - "5 closed, 3 kept running" for five roles - and "closed" read as the run's own doing;
        # girsa-verifier the same morning: a role left open for you and then closed kept its `left` mark the same way)
        if [ ! -e "$NIGHT/$r.closed" ]; then
          if [ -e "$NIGHT/$r.cleared" ]; then say "$r: not running - closed by this run (cleared, then /exit)"
          elif [ -e "$NIGHT/$r.land-sent" ]; then say "$r: not running - closed after its $FINISH_EXIT"
          else say "$r: not running - closed outside this run"; touch "$NIGHT/$r.outside"; fi
          rm -f "$NIGHT/$r.kept" "$NIGHT/$r.left" "$NIGHT/$r.nopane"; touch "$NIGHT/$r.closed"
        fi
        continue
      fi
      open=$((open + 1))
      if [ -e "$NIGHT/$r.closed" ]; then   # closed by this run and started again: its finish starts over
        # (2026-10-10: a run held open over a day kept the markers of three roles it had closed; started again, each would
        # have been read as landing and named "left open" - or cleared - on its first idle two minutes)
        rm -f "$NIGHT/$r.closed" "$NIGHT/$r.outside" "$NIGHT/$r.land-sent" "$NIGHT/$r.land-only" "$NIGHT/$r.landed-kept" "$NIGHT/$r.left" "$NIGHT/$r.asked" "$NIGHT/$r.kept" "$NIGHT/$r.nopane" "$NIGHT/$r.cleared"; say "$r: running again after it was closed - its finish starts over"
        pending=$((pending + 1)); continue
      fi
      pane=$(place_of "$r" "$pid")
      [ $? != 142 ] || { no_answer; pending=$((pending + 1)); continue; }
      bw=""   # a Board wait only is not work (only_board_waits, above)
      if [ "$st" = "busy" ] && only_board_waits "$pid"; then st=idle; bw=" (only a Board wait running)"; fi
      if [ -e "$NIGHT/$r.cleared" ]; then   # cleared and sent /exit: waiting for it to close, five minutes at most
        if [ -n "$(find "$NIGHT/$r.cleared" -mmin +5 2>/dev/null)" ]; then
          notify "$r: cleared but still running five minutes after /exit - left open for you"
          rm -f "$NIGHT/$r.cleared"; touch "$NIGHT/$r.left"
        else pending=$((pending + 1)); landing=$((landing + 1)); fi
        continue
      fi
      # LANDED AND SAID SO: cleared and closed now - not waiting for it to be idle, nor for you, whatever its context
      if [ -n "$pane" ] && [ ! -e "$NIGHT/$r.landed-kept" ] && [ "$(quiet_for "$sid" "$r")" -ge "$FINISHED_QUIET" ] \
          && said_ready "$sid" "$r"; then
        if [ -e "$NIGHT/$r.land-only" ]; then keep_landed "$r"; continue; fi
        say "$r: its last message says it is ready to clear$bw - /clear, /exit"
        close_in "$pane" || { pending=$((pending + 1)); continue; }
        rm -f "$NIGHT/$r.kept" "$NIGHT/$r.left"; touch "$NIGHT/$r.cleared"
        pending=$((pending + 1)); landing=$((landing + 1)); continue
      fi
      if [ "$st" = "busy" ] && [ -e "$NIGHT/$r.left" ]; then   # someone is working with it again: start over
        rm -f "$NIGHT/$r.left" "$NIGHT/$r.land-sent" "$NIGHT/$r.asked"; say "$r: busy again after it was left open - its finish starts over"
        pending=$((pending + 1)); continue
      fi
      if [ -e "$NIGHT/$r.kept" ]; then   # kept running tonight; worked with again, it is looked at again when idle
        [ "$st" = "busy" ] && { rm -f "$NIGHT/$r.kept" "$NIGHT/$r.landed-kept"; say "$r: busy again after it was kept - looked at again when idle"; pending=$((pending + 1)); }
        continue
      fi
      [ -e "$NIGHT/$r.left" ] || pending=$((pending + 1))     # a role left open for you holds the run no longer
      if [ -e "$NIGHT/$r.land-sent" ]; then
        [ -e "$NIGHT/$r.left" ] && continue
        landing=$((landing + 1))
        q=$(quiet_for "$sid" "$r")
        # THE COMMAND TYPED, NOTHING FINISHED (2026-10-30 and 10-31: every role after its /land was asked to report back or said to be asking
        # you something, then left open): answered by a notice Claude Code wrote itself, its weekly limit - or, where
        # it left no record, its transcript unchanged since the command was typed. Named for what it is, idle or waiting.
        if { [ "$st" = "idle" ] && [ "$q" -ge "$FINISHED_QUIET" ]; } || [ "$st" = "waiting" ]; then
          sent=$(stat -f %m "$NIGHT/$r.land-sent")
          if [ $(( $(date +%s) - q )) -lt "$sent" ]; then
            notify "$r: its transcript has not changed since $FINISH_EXIT was typed - it did not reach the session; left open for you"
            touch "$NIGHT/$r.left"; continue
          fi
          n=$("$PY" "$HERE/role_usage.py" synthetic-after "$(transcript_of "$sid" "$r")" "$sent" 2>/dev/null)
          if [ -n "$n" ]; then
            notify "$r: $FINISH_EXIT was answered by a notice, not a finish - $n - left open for you"
            touch "$NIGHT/$r.left"; continue
          fi
        fi
        if [ "$st" = "idle" ] && [ "$q" -ge "$FINISHED_QUIET" ]; then
          # THE PANE'S RECENT HISTORY, ITS WRAPPED LINES JOINED (2026-10-09, the night of 10-08: the builder and the verifier
          # said "ready to clear" and were left open - the phrase had scrolled above the visible pane, or a narrow pane
          # broke it across two lines; the steward wrote "can be cleared")
          # (a pi role's from its presence, never off its screen: mishmeret-verifier's NIT 1 on f9ce22e)
          if [ -n "$pane" ] && if is_pi "$r" || [ "$pane" = "bg.$r" ]; then said_ready "$sid" "$r"
              else screen=$(term_capture "$pane" 200); [ $? != 142 ] || { no_answer; continue; }
                printf '%s\n' "$screen" | grep -qE "$READY_LINE"; fi; then
            if [ -e "$NIGHT/$r.land-only" ]; then keep_landed "$r"; continue; fi
            say "$r: finished and says it is ready to clear - /clear, /exit"
            close_in "$pane" || continue
          elif [ ! -e "$NIGHT/$r.asked" ]; then
            # ASKED ONCE TO REPORT BACK before it is left open (the reviewer, 2026-10-10: "when each agent is idle, tell it
            # to land and report back that it is ready to clear" - the operator's landing of 10-09 left out the sentence
            # and held the run open a day)
            say "$r: finished without saying it is ready to clear - asked to report back"
            ask_in "$pane" "$ASK_READY" && touch "$NIGHT/$r.asked"
          else
            notify "$r: asked, and still did not say it is ready to clear - left open for you"; touch "$NIGHT/$r.left"
          fi
        elif [ "$st" = "waiting" ]; then
          notify "$r: stopped to ask you something while finishing - left open for you"; touch "$NIGHT/$r.left"
        fi
        continue
      fi
      [ "$you" -ge "$YOU_IDLE" ] || continue
      q=$(quiet_for "$sid" "$r")
      { [ "$st" = "idle" ] && [ "$q" -ge "$ROLE_IDLE" ]; } || continue
      if [ -z "$pane" ]; then
        [ -e "$NIGHT/$r.nopane" ] || { notify "$r: its tmux pane was not found - not finished"; touch "$NIGHT/$r.nopane"; }
        # nothing more this run can do for it; one left open is off the count already (#2404, LOW 2)
        [ -e "$NIGHT/$r.left" ] || pending=$((pending - 1)); continue
      fi
      # A PANE HOLDING ONLY A /clear HAS NOTHING TO LAND (2026-11-04, the architect's finding: a pane cleared by hand and
      # left open was sent a whole /land, "its context could not be read"): no assistant turn in its transcript - /exit,
      # closed like one this run cleared
      f=$(transcript_of "$sid" "$r")
      if [ -n "$f" ] && ! grep -Eq '"type": ?"assistant"' "$f"; then
        say "$r: its pane holds only a /clear - nothing to finish; /exit"
        type_in "$pane" "/exit"; sleep "$GAP"
        rm -f "$NIGHT/$r.kept" "$NIGHT/$r.left"; touch "$NIGHT/$r.cleared"; landing=$((landing + 1)); continue
      fi
      # A PLAN WINDOW AT ITS LIMIT: no command, which a session at the limit answers with a notice and finishes nothing
      # (2026-10-30; the Board's #118, A). Named once; the first night run after the reset finishes it.
      lim=$("$PY" "$HERE/board.py" at-limit 2>/dev/null)
      if [ -n "$lim" ]; then
        [ -e "$NIGHT/$r.limit" ] || { notify "$r: not finished - limit, $lim; the next night run tries again"; touch "$NIGHT/$r.limit"; }
        [ -e "$NIGHT/$r.left" ] || pending=$((pending - 1)); continue
      fi
      # WAITING FOR ANOTHER ROLE'S WORK (the comment at the top): that role still running, and not kept, left open or
      # closed by this run - so work may still come; tonight 2026-10-11 the builder's HANDOFF reached the verifier 37 s
      # after the command was typed
      w=$("$PY" "$HERE/board.py" waiting-for "$r" 2>/dev/null)
      if [ -n "$w" ] && [ "$(role_info "$w" | cut -d' ' -f1)" != "absent" ] \
          && [ ! -e "$NIGHT/$w.kept" ] && [ ! -e "$NIGHT/$w.left" ] && [ ! -e "$NIGHT/$w.closed" ]; then
        [ -e "$NIGHT/$r.waits" ] || { say "$r: its corner says it is waiting for $w, still running - not idle, looked at again next pass"; touch "$NIGHT/$r.waits"; }
        continue
      fi
      rm -f "$NIGHT/$r.waits"
      ctx=$(context_of "$sid" "$r")
      if [ "${ctx:-0}" -lt "$CONTEXT_LIMIT" ]; then   # finished, then kept running - never cleared (land-only)
        if [ "${ctx:-0}" -gt 0 ]; then say "$r: context ${ctx} tokens, under ${CONTEXT_LIMIT} - $FINISH_EXIT, then kept running"
        else say "$r: its context could not be read - $FINISH_EXIT, then kept running"; fi
        ask_in "$pane" "$FINISH_EXIT" || continue
        touch "$NIGHT/$r.land-sent" "$NIGHT/$r.land-only"; landing=$((landing + 1)); continue
      fi
      say "$r: idle${bw}, last turn ${q}s ago; you idle ${you}s; context ${ctx} tokens - $FINISH_EXIT"
      ask_in "$pane" "$FINISH_EXIT" || continue
      touch "$NIGHT/$r.land-sent"; landing=$((landing + 1))
    done
    [ "$pending" -gt 0 ] || break       # every role closed, kept running, or left open for you
    if [ -n "$DRY" ]; then say "(dry run) one look: $open running, $pending to look at, $landing finishing; you idle ${you}s"; exit 0; fi
    if [ "$landing" -gt 0 ]; then sleep "$POLL"; else sleep "$CHECK_EVERY"; fi
  done
  closed=$(ls "$NIGHT"/*.closed 2>/dev/null | wc -l | tr -d ' ')
  say "the night's work is done: $closed closed ($(ls "$NIGHT"/*.outside 2>/dev/null | wc -l | tr -d ' ') of them outside this run), $(ls "$NIGHT"/*.kept 2>/dev/null | wc -l | tr -d ' ') kept running, $(ls "$NIGHT"/*.left 2>/dev/null | wc -l | tr -d ' ') left open for you, $(ls "$NIGHT"/*.nopane 2>/dev/null | wc -l | tr -d ' ') whose pane was not found, $(ls "$NIGHT"/*.limit 2>/dev/null | wc -l | tr -d ' ') not finished for the plan's limit"
  if [ "$closed" -eq 0 ]; then say "no role was closed - no update"; exit 0; fi
  any_claude || { say "every role is run by pi - no claude update (pi updates itself)"; exit 0; }
  if [ -n "$DRY" ]; then say "(dry run) would run claude update, then end - nothing started again"; exit 0; fi
  claude update >> "$NIGHT/log.txt" 2>&1
  say "Claude Code is now $(claude --version 2>/dev/null)"
  # THE RUN ENDS HERE - no alert, no Go, nothing started (the comment at the top; and never unattended - the reviewer,
  # 2026-10-27: "no to restarting roles at night - they will then start working w/o superv. [without supervision] and
  # burn thru tokens")
  say "$closed closed and not started again - start them, each in its pane, with: bash agents.sh"
  exit 0
fi

# AN UNKNOWN OPTION IS REFUSED, never the morning run (mishmeret-verifier on notes/PLAN-CPU-WATCH.md: a pin without
# --install-cpu-watch took it as the morning run's step 1)
case "${1:-}" in
  -*) echo "$(basename "$0"): no option ${1} here - its options are in its head (bash $0 with none is the" \
           "morning run)" >&2
      exit 2 ;;
esac

states() {   # one line per role: "name status" (status "absent" when no session of that name is listed; a busy role
             # whose turn has ended is idle - 0NA, 2026-10-26: the operator's keep-alive loop kept it busy to this wait)
  local r; for r in $ROLES; do echo "$r $(role_state "$r")"; done
}
# A ROLE THAT IS NOT RUNNING IS NOT WAITED FOR (the reviewer, 2026-10-08: "The start script spins on missing agents" -
# an absent role counted as busy, so the wait never ended). It is named once, and again at step 3.
busy_ones() { states | awk '$2 != "idle" && $2 != "absent" {printf "%s (%s) ", $1, $2}'; }
absent_ones() { states | awk '$2 == "absent" {printf "%s ", $1}'; }

wait_all_idle() {   # $1 = seconds every running role must stay idle in a row; $2 = "start" at step 1 only
  local quiet=0 b a
  a=$(absent_ones)
  # NONE RUNNING AT STEP 1, NOTHING TO FINISH: start them (the reviewer, 2026-10-27: "agents_morning should just call
  # agents when appr. [appropriate] rather than tell me to do it" - after a restart of the Mac it said "Start them with:
  # bash agents.sh"); plain agents.sh, never --restart, ends nothing. Gone during step 2, they stopped without
  # finishing: a stop that names --resume, never fresh sessions over them (girsa-verifier's LOW on c524fb2e)
  if [ "$(echo $a | wc -w)" -eq "$(echo $ROLES | wc -w)" ]; then
    if [ "${2:-}" = "start" ]; then
      echo "  No role session is running (claude agents lists none of the roles) - starting them: bash agents.sh"
      exec bash "$DIR/agents.sh"
    fi
    echo
    echo "  No role session is running any more (claude agents lists none of the roles): they stopped during step 2."
    echo "  Resume each with its context: bash agents.sh --resume"
    exit 1
  fi
  [ -z "$a" ] || echo "  Not running, so not waited for: $a"
  while [ "$quiet" -lt "$1" ]; do
    b=$(busy_ones)
    if [ -n "$b" ]; then quiet=0; printf '\r  waiting for: %-100s' "$b"; else quiet=$((quiet + 10)); printf '\r  all idle for %ss%-90s' "$quiet" ""; fi
    sleep 10
  done
  echo
}

only_its_own || exit 1
echo "Step 1 - waiting until all the roles are idle."
wait_all_idle 30 start
echo
need_command "$FINISH" finish_command
echo "Step 2 - $FINISH in each role's pane. Each finishes its session and ends by saying it is ready to clear;"
echo "         it is then cleared, exited and started again in its pane. Answer any question one asks you in its pane."
# each role's session, for step 3 - `?` when the list could not be read (mishmeret-verifier's LOW 2: `-` read as a value)
BEFORE=$(for r in $ROLES; do i=$(role_info "$r"); [ "${i%% *}" = unknown ] && echo "$r ?" || echo "$r $(echo "$i" | cut -d' ' -f2)"; done)
read -r -p "         Type yes to send $FINISH - to the others first, the operator last (anything else: you type it): " answer
send_land() {   # roles...
  local r pane a
  for r in "$@"; do
    pane=$(pane_of "$r")
    if [ -n "$pane" ] && is_pi "$r"; then   # its extension sends it (notes/PLAN-PI-FIRST-CLASS.md, item 4)
      a=$(pi_ask "$r" command "$FINISH")
      if [ "$a" = sent ]; then echo "         sent to $r (its pi extension)"
      else echo "         $r: its extension did not take $FINISH ($a) - type it in its pane yourself"; fi
    elif [ -n "$pane" ]; then
      if term_send "$pane" "$FINISH"; then echo "         sent to $r ($pane)"
      else echo "         $r: $FINISH was not typed - words are standing in its prompt, or none was found; type it there yourself"; fi
    elif [ "$(role_info "$r" | cut -d' ' -f1)" = unknown ]; then
      echo "         $r: its session could not be read (claude agents) - type $FINISH in its pane yourself"
    else echo "         $r: its pane was not found - type $FINISH in it yourself"; fi
  done
}
update_claude() {   # while the sessions finish: a running session keeps the version it started with, and the fresh
                    # session each role is started in is on the new one (the reviewer, 2026-10-06: "do claude update
                    # right after telling the sessions to land and before starting new sessions")
  any_claude || { echo "         Every role is run by pi - Claude Code is not updated."; return; }
  echo "         Updating Claude Code (claude update):"
  claude update 2>&1 | sed 's/^/           /'
  echo "         Claude Code is now $(claude --version 2>/dev/null)."
}
wait_landed() {
  sleep 30
  echo "         Waiting until all have been idle for two minutes running."
  wait_all_idle 120
}
if [ "$answer" = "yes" ]; then
  # the operator last: the others' changes land in the main tree, and the operator's own finish checks what landed
  send_land $(for r in $ROLES; do [ "$r" = "$MM_OPERATOR_ROLE" ] || printf '%s ' "$r"; done)
  update_claude
  wait_landed
  send_land "$MM_OPERATOR_ROLE"
  wait_landed
else
  read -r -p "         Press Enter once you have typed $FINISH in every role's pane (the operator last). " _
  update_claude
  wait_all_idle 120
fi
echo
# STEP 3 NAMES, IT STARTS NOTHING (the comment at the top): by its session, not by its process - a role the Stop hook
# did not reach is running and idle, in the session it had
echo "Step 3 - each role now:"
for r in $ROLES; do
  was=$(printf '%s\n' "$BEFORE" | awk -v r="$r" '$1 == r {print $2}'); info=$(role_info "$r"); now=$(echo "$info" | cut -d' ' -f2)
  if [ "${info%% *}" = "absent" ]; then echo "         $r: not running - bash agents.sh starts it in its pane"
  elif [ "${info%% *}" = "unknown" ]; then
    echo "         $r: its session could not be read (claude agents) - look at its pane"
  elif [ "$was" = "?" ]; then
    echo "         $r: its session before step 2 could not be read (claude agents) - look at its pane"
  elif [ "$now" != "$was" ]; then echo "         $r: finished, and started again in a new session"
  elif is_bg "$r" && said_ready "$now" "$r"; then
    echo "         $r: said it is ready to clear and is still in the session it had - the project's settings do not name"
    echo "           the Stop hook (finish_hook.py), or it could not run agents.sh --next. claude stop it, then: bash agents.sh $r"
  elif ! is_pi "$r" && pane=$(pane_of "$r") && [ -n "$pane" ] && term_capture "$pane" 200 | grep -qE "$READY_LINE"; then
    # (Claude Code's alone: a pi role is not read off its screen, nor told Claude Code's commands - NIT 1 on f9ce22e)
    echo "         $r: said it is ready to clear and is still in the session it had - the project's settings do not name"
    echo "           the Stop hook (finish_hook.py), or it could not run agents.sh --next. Type /clear and /exit in its pane, then: bash agents.sh"
  else echo "         $r: still in the session it had - it did not finish; look at its pane"; fi
done
