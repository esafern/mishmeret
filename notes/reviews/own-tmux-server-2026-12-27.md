# Our own move to a tmux server of our own: the check (#2889)

mishmeret-verifier, 2026-12-27. df151eb01b04b0e07a610c54de1a5d55a0979d04, operator-tmux-socket, one line of .claude/mishmeret.json on
main 814408a8: `"tmux_socket": "mishmeret"` (Board #201 A). The key's own build: tmux-socket-build-2026-12-26.md. No pin moves.

Verdict: **READY TO LAND** (#2892). The commit needs no change. One LOW, in docs/REFERENCE.md; two conditions on the day's order.

## Run

A placeholder project with that line, on a tmux folder of its own; the builder and this role as real Claude Code with a stand-in model,
the architect as a stub and as the real pi with no login; the session on the default server beside another one, ended with the
reviewer's own command (b201/move2.sh, pi.sh).

1. THE FENCED ROLES. The builder, cut in a turn: `bash agents.sh` brings it back on the new server in its fence, with its door, its home
   and the same session, told that it was killed; its finish there is as on any day. The architect: by its name it starts there in its
   fence with its door, afresh; `bash agents.sh` alone passes it over.
   LOW: REFERENCE.md, "Moving a running project", step 3: agents.sh "brings back the roles that were cut". pi ends on a hangup with the
   reason "quit", board.killed() reads "other" alone, and an on-call role with nothing to go on with is left to its work. Unmended: a pi
   role cut in a turn stands still till a new message. For the day: let it finish first, or start it by its name.
2. NOTHING ELSE NAMES THE DEFAULT SERVER OR KEEPS A PANE (read, at f645bd89): hand.py, cpu_watch.py and board_server.py call no tmux;
   each tmux call of the scripts names the socket but the one that looks for the old session; closing/ holds no pane now.
3. THE KEY LIVE, THE OLD SESSION UP: agents.sh refuses, by a name too, and says what to type; the running roles are untouched; a role
   that finishes is not cleared. Three passes of the watch, had it been left on: nobody started, rung or told.
   THE CONDITIONS: the kill waits for the end of the operator's land.py, a child of its pane (a hangup releases the hold, by its code,
   but main's last gate then has no result); and no landing, long job or turn of ours runs at the kill. So the reviewer is needed at the
   end alone: the landing begins some 40 minutes before the time they name.

Under a bare bash, pi once outlived the kill, with no terminal, and agents.sh then refused another; a hangup sent to it by hand ended it.
Under zsh, which our panes run, it ended 12 times of 12 (hup.sh, hup2.sh). Why bash differs was not looked for.

Beside it, at the head: role_guard.py --tools, hand.py --check, cpu_watch.py --check, rc 0; the tests found reading our own config, 80
and 28 passed; the lane check PASS, no roster there; the merges with main and with builder-board-open clean.

NOT RUN: the whole suite, the gate's; pi cut in the middle of a turn, the trial having no model; land.py cut by a hangup; anything on a
live server.

## This role's own fault

The first two runs started the trial's tmux server from this session's shell, so an unfenced role's pane had the real home, and its
hooks wrote three rows on the live Board under this role's name: two starts and an end, "other", at 11:08:09. It reads as a kill: one of
the two in a day after which a role is resumed. The Board was not touched for it; a row of this role's own (R26). The server now starts
by `env -i` with the trial's home, and the script stops before any role starts when it has another. Probes: verifier-keep/b201/.

Net code lines: 0. R5: nothing new is written.
