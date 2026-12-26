# term.sh - the session scripts' one terminal (notes/PLAN-TERMINAL-ADAPTER.md; the reviewer, 2026-11-25: "small
# terminal adapter", then "wezterm"). Every step agents.sh, agents-morning.sh and agents-lib.sh take in a terminal is
# a function here, each in tmux's form and in WezTerm's; the scripts name no terminal themselves (a test holds them
# to it). Sourced by agents-lib.sh, never run alone. Which one: the config's `terminal` (MM_TERMINAL), tmux when absent,
# read at each call - agents-lib.sh sources this before it reads the config. It sets SESSION and MM_STATE_DIR.
#
# WEZTERM'S FORMS, as probed and measured (the plan's head; WezTerm 20240203): a session is a workspace; a pane's tags
# (tmux's own options, @role and @colour) are lines of a file, <state_dir>/panes-<session>.tsv, begun afresh by
# term_new - pane ids repeat across servers (girsa-architect's Q2, measured), so a file a server left behind would
# give a new pane another's role; a pane's command is its tty's foreground process; a capture joins a line whose text
# fills its pane to the next, as tmux's -J does (a line wrapped at a space stays two: WezTerm pads a line with spaces,
# as Claude Code's screen does, so a full one alone is read as wrapped - the measure). None: the pane border's label
# (the tab's title instead), the tiled layout, a settings file. agents.sh runs only inside a WezTerm window, whose
# server its panes are spawned into (Q4).
#
# THE KILL IS WRITTEN OUT, never behind a variable or a shell function: the role guard reads a script with what it
# sources (role_guard.py, _sourced) and refuses either terminal's kill on its live panes.

# A BACKGROUND ROLE'S PLACE IS `bg.<role>` (notes/PLAN-BACKGROUND.md; the config's `background`): a role in one of Claude
# Code's background sessions has no pane, and the scripts hand this in a pane's stead. The steps they take with a role
# - type, read its screen, its command, its tag - have a third form here, background.py's, whatever the terminal.
term_bg() { MISHMERET_CONFIG="$MISHMERET_CONFIG" "${MM_PYTHON:-python3}" "$(dirname "${BASH_SOURCE[0]}")/background.py" "$@"; }

# A TMUX SERVER OF THE PROJECT'S OWN (notes/PLAN-TMUX-SERVERS.md, step 2; the reviewer's Board #62): with the config's
# `tmux_socket` every call below names it, and a `kill-server` for one project ends no other's. `-L` goes before $TMUX,
# so a script run in a pane of another server reaches this one. TWO CALLS GO PAST A SHELL FUNCTION and name it
# themselves: `env ... tmux` (term_new) and `exec tmux` (term_attach)
# EACH CALL ENDS WITHIN 20 SECONDS (notes/PLAN-TIMEOUT-MANAGER.md; the reviewer's Board #203 A): one that a stopped
# server never answered held the watch for 16 hours. Cut, it is 142, which no caller takes for an answer. perl stays its
# parent and passes on what it says: a tmux client hands its output to the server, so a reader of that output, $(...),
# would wait on after the client is dead. attach-session (term_attach) alone goes past it, being meant to stay
limited() {   # command... -> what it prints and its exit, or 142 when it was ended at the limit
  perl -e '$| = 1; $t = shift; $p = open($f, "-|", @ARGV) or exit 127; $SIG{ALRM} = sub { kill 9, $p; exit 142 };
    alarm $t; print while <$f>; close $f; exit($? & 127 ? 128 + ($? & 127) : $? >> 8)' "${MM_TMUX_LIMIT:-20}" "$@"
}
tmux() { limited tmux ${MM_TMUX_SOCKET:+-L "$MM_TMUX_SOCKET"} "$@"; }

term_tags_file() { echo "$MM_STATE_DIR/panes-$1.tsv"; }   # session -> WezTerm's tags file

term_wez_panes() {   # session -> "pane_id cols tty_name" for each of its panes (WezTerm)
  wezterm cli --no-auto-start list --format json 2>/dev/null | python3 -c '
import json, sys
for p in json.load(sys.stdin):
    if p.get("workspace") == sys.argv[1]:
        print(p["pane_id"], p["size"]["cols"], p.get("tty_name") or "-")' "$1"
}

term_panes() {   # session -> its pane ids, one a line
  if [ "${MM_TERMINAL:-}" = wezterm ]; then term_wez_panes "$1" | cut -d' ' -f1
  else tmux list-panes -s -t "$1" -F '#{pane_id}' 2>/dev/null; fi
}

term_has() {   # session -> success while it is running; 142 when tmux gave no answer, which is not "no"
  if [ "${MM_TERMINAL:-}" = wezterm ]; then [ -n "$(term_panes "$1")" ]
  else tmux has-session -t "$1" 2>/dev/null; fi
}

term_kill() {   # session -> every pane of it closed (and WezTerm's tags file with them)
  if [ "${MM_TERMINAL:-}" = wezterm ]; then
    local p
    for p in $(term_panes "$1"); do wezterm cli --no-auto-start kill-pane --pane-id "$p"; done
    rm -f "$(term_tags_file "$1")"
  else
    tmux kill-session -t "$1"
  fi
}

term_new() {   # session dir -> its first pane, made in dir; its id
  if [ "${MM_TERMINAL:-}" = wezterm ]; then
    [ -n "${WEZTERM_UNIX_SOCKET:-}" ] || { echo "$(basename "$0"): the config's terminal is wezterm - run this from a WezTerm window, whose server the roles' panes are made in (none is started by a script)" >&2; exit 1; }
    mkdir -p "$MM_STATE_DIR" && : > "$(term_tags_file "$1")"
    wezterm cli --no-auto-start spawn --new-window --workspace "$1" --cwd "$2"
  else   # launchd's watch has no TERM, so tput sizes nothing and tmux refuses -x "": a fixed size then (the log's M32).
         # tput's stderr kept: inside $(...) it is how tput reads the terminal (sent to /dev/null, 80x24 - LOW 1)
    # NO PROJECT'S CONFIG OR ROLE IN THE PANES (notes/PLAN-SESSION-FAULTS.md; the operator's #308): a tmux server takes
    # its starter's environment as its global one, and one project's agents.sh gave every pane its config. Started
    # without them; removed from this session for a server another started; the first pane, made before the removal
    # (V144 LOW 1), made again
    local pane x
    # NO SECOND SET OF PANES AT THE MOVE to a server of its own: the session still on the default one is ended first
    if [ -n "${MM_TMUX_SOCKET:-}" ]; then
      limited tmux -L default has-session -t "=$1" 2>/dev/null
      case $? in
        0) echo "$(basename "$0"): the config gives the roles a tmux server of their own (tmux_socket: $MM_TMUX_SOCKET), and the session $1 is still on the default one - end it there first (tmux -L default kill-session -t '=$1'), then run this again" >&2
           return 1 ;;
        142) echo "$(basename "$0"): tmux's default server gave no answer, so whether the session $1 is still on it is not known - nothing made" >&2
             return 1 ;;
      esac
    fi
    pane=$(limited env $(printf -- '-u %s ' $TERM_DROP) tmux ${MM_TMUX_SOCKET:+-L "$MM_TMUX_SOCKET"} new-session -d -s "$1" -x "$(tput cols || echo 200)" \
      -y "$(tput lines || echo 50)" -c "$2" -P -F '#{pane_id}') || return 1
    for x in $TERM_DROP; do tmux set-environment -t "$1" -r "$x"; done
    tmux respawn-pane -k -c "$2" -t "$pane"
    # THE PROJECT'S NAME ON THE WINDOW (notes/PLAN-WINDOW-TITLE.md; the reviewer, 2026-12-17): the terminal's title the
    # project's full name, the window "<nickname> (tmux)" (rename-window also stops automatic-rename). This session's
    # alone, never -g: the projects share one server. tmux reads `#` as a format and `%` as strftime's: each doubled
    local title="${MM_PROJECT//\#/##}"
    tmux set-option -t "$1" set-titles on
    tmux set-option -t "$1" set-titles-string "${title//\%/%%}"
    tmux rename-window -t "$pane" "${MM_NICKNAME:-$MM_PROJECT} (tmux)"
    echo "$pane"
  fi
}
TERM_DROP="MISHMERET_CONFIG MISHMERET_CONFIG_BY_SHIM MISHMERET_AS CLAUDE_CODE_AGENT MISHMERET_ROLE MISHMERET_WOKEN MISHMERET_DOOR"

term_split() {   # pane across|down dir -> a new pane beside it (across) or below it, made in dir; its id
  if [ "${MM_TERMINAL:-}" = wezterm ]; then
    local side=--bottom; [ "$2" = across ] && side=--right
    wezterm cli --no-auto-start split-pane --pane-id "$1" "$side" --cwd "$3"
  else
    local side=-v; [ "$2" = across ] && side=-h
    tmux split-window "$side" -t "$1" -c "$3" -P -F '#{pane_id}'
  fi
}

term_send() {   # pane text -> the text typed into the pane, then Enter
  [ -n "$1" ] || return 1       # to tmux an empty pane is the active one, another role's
  # ENTER IN A CALL OF ITS OWN, HALF A SECOND LATER (message #79; notes/PLAN-WATCH-RING.md): Claude Code reads a long
  # line and its Enter, arriving together, as one paste, and the Enter stays in it - the line stands unsent
  # In the background /exit is `claude stop`, since Claude Code's own does not end such a session; it cuts a turn that
  # is going, so its caller looks first whether it is idle, and after it whether it left
  case "$1" in bg.*)
    if [ "$2" = /exit ]; then term_bg stop "${1#bg.}" >/dev/null 2>&1; return 0; fi
    term_bg type "${1#bg.}" "$2"; return ;;
  esac
  if [ "${MM_TERMINAL:-}" = wezterm ]; then
    wezterm cli --no-auto-start send-text --pane-id "$1" --no-paste "$2"; sleep 0.5
    wezterm cli --no-auto-start send-text --pane-id "$1" --no-paste $'\r'
  else tmux send-keys -t "$1" -l "$2" && sleep 0.5 && tmux send-keys -t "$1" Enter; fi   # a text cut off: no Enter
}

term_capture() {   # pane -e|lines -> its screen with its colours (-e), or its last LINES lines, each wrapped line joined
  # in the background what an attach writes, its words placed by column: for in_prompt alone, no text is found in it
  case "$1" in bg.*) term_bg screen "${1#bg.}" 2>/dev/null; return ;; esac
  if [ "${MM_TERMINAL:-}" = wezterm ]; then
    if [ "$2" = -e ]; then wezterm cli --no-auto-start get-text --pane-id "$1" --escapes; return; fi
    local cols; cols=$(term_wez_panes "$SESSION" | awk -v p="$1" '$1 == p {print $2}')
    wezterm cli --no-auto-start get-text --pane-id "$1" --start-line "-$2" | python3 -c '
import sys
width, held = int(sys.argv[1]) if sys.argv[1] else -1, ""     # its width unknown: nothing joined
for line in sys.stdin.read().split("\n"):
    held += line
    if len(line.rstrip(" ")) != width:      # a screen pads its lines with spaces: only a full one was wrapped
        print(held)
        held = ""
if held:
    print(held)' "$cols"
  elif [ "$2" = -e ]; then tmux capture-pane -e -p -t "$1" 2>/dev/null
  else tmux capture-pane -p -J -S "-$2" -t "$1" 2>/dev/null; fi
}

term_cmd() {   # pane -> the command in its foreground: the shell's own name while it is at its prompt
  # a background place is "at its shell" when no session of its role runs; unread, it is not
  case "$1" in bg.*) term_bg running "${1#bg.}" 2>/dev/null; [ $? = 1 ] && echo sh || echo claude; return ;; esac
  # BY THE TTY'S FOREGROUND PROCESS, for tmux as for WezTerm (#47): tmux's #{pane_current_command} named the shell while
  # `git diff | more` stood in the pane - git had exited, the pager ran on - and a start line was typed into the pager
  local tty
  if [ "${MM_TERMINAL:-}" = wezterm ]; then tty=$(term_wez_panes "$SESSION" | awk -v p="$1" '$1 == p {print $3}')
  else tty=$(tmux display-message -p -t "$1" '#{pane_tty}' 2>/dev/null); fi
  [ -n "$tty" ] && [ "$tty" != - ] || return 0
  ps -o stat=,comm= -t "${tty#/dev/}" 2>/dev/null | awk '$1 ~ /\+/ {n = split($2, a, "/"); print a[n]; exit}'
}

term_pane_of_pid() {   # session pid -> the pane whose shell is the process's parent (a role's session, started there)
  local ppid; ppid=$(ps -o ppid= -p "$2" 2>/dev/null | tr -d ' ')
  [ -n "$ppid" ] || return 0
  if [ "${MM_TERMINAL:-}" = wezterm ]; then
    local tty; tty=$(ps -o tty= -p "$ppid" 2>/dev/null | tr -d ' ')
    [ -n "$tty" ] && term_wez_panes "$1" | awk -v t="/dev/$tty" '$3 == t {print $1}'
  else
    local list; list=$(tmux list-panes -s -t "$1" -F '#{pane_pid} #{pane_id}' 2>/dev/null) || return     # 142: no answer
    printf '%s\n' "$list" | awk -v p="$ppid" '$1 == p {print $2}'
  fi
}

term_tag() {   # pane key value -> the pane tagged (tmux: its own option @key; WezTerm: a line of the session's tags file)
  case "$1" in bg.*) return 0 ;; esac                    # its name says its role
  if [ "${MM_TERMINAL:-}" = wezterm ]; then printf '%s\t%s\t%s\n' "$1" "$2" "$3" >> "$(term_tags_file "$SESSION")"
  else tmux set-option -p -t "$1" "@$2" "$3"; fi
}

term_tag_of() {   # pane key -> its tag, the latest given; nothing when it has none
  case "$1" in bg.*) [ "$2" = role ] && echo "${1#bg.}"; return 0 ;; esac
  if [ "${MM_TERMINAL:-}" = wezterm ]; then
    awk -F'\t' -v p="$1" -v k="$2" '$1 == p && $2 == k {v = $3} END {print v}' "$(term_tags_file "$SESSION")" 2>/dev/null
  else
    tmux show-options -pv -t "$1" "@$2" 2>/dev/null
  fi
}

term_list() {   # session -> "pane role command" for each of its panes (the command term_cmd's, for both: #47)
  if [ "${MM_TERMINAL:-}" = wezterm ]; then
    local p; for p in $(term_panes "$1"); do echo "$p $(term_tag_of "$p" role) $(term_cmd "$p")"; done
  else
    local p r _; while read -r p r _; do echo "$p $r $(term_cmd "$p")"; done < <(tmux list-panes -s -t "$1" -F '#{pane_id} #{@role}')
  fi
}

term_label() {   # session -> each pane labelled with its role in its colour (tmux's border); WezTerm: the tab's title
  if [ "${MM_TERMINAL:-}" = wezterm ]; then
    wezterm cli --no-auto-start set-tab-title --pane-id "$(term_panes "$1" | head -1)" "$1" 2>/dev/null
  else
    tmux set-option -w -t "$1" pane-border-status top
    tmux set-option -w -t "$1" pane-border-format ' #[fg=#{@colour},bold]#{@role}#[default] '
  fi
}

term_layout() {   # session -> its panes tiled (tmux); WezTerm keeps the splits as made
  [ "${MM_TERMINAL:-}" = wezterm ] || tmux select-layout -t "$1" tiled
}

term_focus() {   # pane -> the pane selected
  if [ "${MM_TERMINAL:-}" = wezterm ]; then wezterm cli --no-auto-start activate-pane --pane-id "$1"
  else tmux select-pane -t "$1"; fi
}

term_conf() {   # file -> the terminal's settings loaded from it, when it is there (tmux's; WezTerm reads its own)
  [ "${MM_TERMINAL:-}" = wezterm ] || { [ -f "$1" ] && tmux source-file "$1"; }
  return 0
}

term_attach() {   # session -> this terminal shows it: tmux attaches; the WezTerm window already holds its panes
  if [ "${MM_TERMINAL:-}" = wezterm ]; then exit 0; fi
  exec tmux ${MM_TMUX_SOCKET:+-L "$MM_TMUX_SOCKET"} attach-session -t "$1"
}
