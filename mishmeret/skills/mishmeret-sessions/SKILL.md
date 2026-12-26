---
name: mishmeret-sessions
description: Mishmeret's general procedure for the roles' sessions - starting them with agents.sh (and a role run by pi), the night and morning runs and the two finish commands, a role on call and its idle limit, and a test tmux server - for the operator of a project run with Mishmeret; the project's own skill, if it has one, holds its particulars.
---

Shipped with Mishmeret (`mishmeret/skills/`), linked into the project's `.claude/skills/` by `link_skills.py` from the
commit the project pins. The modes and options are each script's own: read its header (`agents.sh`,
`agents-morning.sh`) - this skill lists none of them.

**Starting the roles:** `bash agents.sh` in the project's main clone, through the project's own copy (its shim names
the config and the pinned commit) - in the reviewer's terminal, never typed in a session: the role guard refuses
`agents.sh` there in every form ([wezterm-live]: it reads term.sh's pane commands; Board #136 A). Each role starts
in a pane of the config's `tmux_session` - a tmux session, or with
the config's `terminal: wezterm` a workspace of the WezTerm window agents.sh is run in (outside one it stops) - from
the main clone, its agent file's effort given. A role whose last session still runs elsewhere is not started twice. A role whose
config entry names `runner: pi` starts under pi with Mishmeret's guard extension and no other (`pi_guard.ts`), fresh,
never resumed; with the extension missing it is not started, and its pane says why.
With the config's `background: true` the Claude Code roles run in background sessions: each pane is a view, closing the
window stops no role, and why one was not started is in `<state_dir>/next.log` (docs/REFERENCE.md, Roles in the
background). Another role's session is not yours to stop, resume or type into, nor to start by `claude --agent` or `pi
--role` (`agents.sh ROLE` does), and the role guard refuses it; name a test session of your own by its id, not by a
variable, and give it no role's name.

**Ending a session:** the project's two commands, never written in a script - the config's `night.finish_command`
ends with "The session is ready to clear." (the role is cleared and started again in its pane by
`finish_hook.py`), and `night.finish_exit_command` with "The session is ready to clear and exit." (nothing is started).
The night run types the second, the morning run the first.

**No keep-alives:** nothing is sent to keep an idle role up. The role guard refuses a SendMessage beginning
`KEEPALIVE` from any role, and `board.py send` refuses one; an idle role goes cold, is finished at its limit, and is
started again by its work.

**On call** (the config's `on_call`, notes/PLAN-RELATIONSHIPS.md and notes/PLAN-IDLE-LIMIT.md): such a role is started
by its work - a Board message or an answer to its item - or once per session of its `with` role, and finished idle its
limit: its `idle` seconds, or with `percentile` the smaller of those and that percentile of its idle waits, once ten
are on the record. `agents.sh --watch` does both; launchd runs it every minute once `bash agents-morning.sh
--install-watch` is run; what it did is in `<state_dir>/next.log`. One that is not `morning` is left down at `bash
agents.sh`; its corner's Start, or `bash agents.sh ROLE` in the reviewer's terminal, starts it.

**A test server:** tmux only as `env -u TMUX TMUX_TMPDIR=<its own folder> tmux ...` or `tmux -S <its own socket>
...`; WezTerm only with `WEZTERM_UNIX_SOCKET=<its own socket>` set, a private server stopped by its pid. agents.sh holds
both terminals' kills, so a test of it names both: `env -u TMUX TMUX_TMPDIR=<folder> WEZTERM_UNIX_SOCKET=<socket>
bash agents.sh`. MAKE THE FOLDER AND SET ITS VARIABLE IN THE SAME COMMAND as the kill: with one that is not there, or
an empty value, tmux says nothing and goes to the live server. The role guard refuses a kill that would reach the live
server, the roles' session or WezTerm's live panes, for every role; `tmux -L <name> kill-...` alone too, since a name
there may be a project's own server.

**The project's own tmux server** (the config's `tmux_socket`): by hand `tmux -L <socket> attach -t <session>`; a bare
`tmux ls` shows the default server alone. The move to one, step by step: docs/REFERENCE.md, The terminal.

**The rules:**
- A pane's words standing at its prompt are never typed over (`agents.sh --next` checks first).
- A session that stopped without finishing is resumed, never started fresh over its work: one that was killed by any
  start, the watch's too (docs/REFERENCE.md, A role that was killed); the rest by `bash agents.sh --resume`, in the
  reviewer's terminal.
- To stop every role, `bash agents-morning.sh --remove-watch` comes first, then the end of the roles' session: with the
  watch there, the roles that were cut are back within a minute. `--install-watch` when they are to go on.
