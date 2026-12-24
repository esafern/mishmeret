# A role does not stop or type into another role's background session (Board #181 A)

## The case

The reviewer's answer: "The guard refuses all of it: stop, rm, attach and background.py on another role's session".
Before any project runs its roles in the background (Board #6), REFERENCE says that the guard does not refuse these.
Probed on main f58d2690 with placeholder names: `claude stop`, `kill` (its other name), `rm`, `attach`, `respawn --all`
(it starts every session again) and `background.py stop|type` are all let through.

ON THE RECORD of the three projects, 337,677 commands: `claude stop` is written 52 times, `rm` 22, `attach` 20,
`respawn` and `kill` once, each read. Most are sentences about the command, its `--help`, or a test session of the
role's own, by its id. Two of the first project's roles stopped or removed background sessions by id; those are off
Claude Code's list now, so whose they were is not known. No other names a role's session. Its reach is another role's
work and authority, so it is built. mishmeret-verifier counted again, subagents too: the same order.

No role on the record runs `agents.sh` or `agents-morning.sh` to stop or type into others: they open the window, start a
role, or install a job. (Counted without the runs that set MISHMERET_CONFIG or TMUX_TMPDIR, which are tests.)

## The design

Two places, since a command's text shows only what is typed. Revised after mishmeret-verifier's #2406.

1. THE GUARD, `session_refusal(command, cwd, role)`, at a command's place, behind the wrappers the guard already reads
   (PREFIX), in `bash -c`, and one level into a script. The acts, each on ANOTHER ROLE'S session:
   - `claude stop|kill|rm|attach|respawn TARGET`; `respawn --all`;
   - `claude ... --resume|-r TARGET`, and `--continue|-c`: words given to a stopped session are typing into it;
   - `background.py stop|type|screen|view|resume ROLE`.
   WHOSE A SESSION IS. A role's name (role_sessions.address, `-N` after it or not): this project's roles and those of
   the projects in `projects` (_other_projects). For the first row Claude Code's own list, `claude agents --json --all`
   (role_sessions._claude_rows), its background rows alone: the verbs find no interactive session (measured). For a
   resume the transcript's own record of its role (role_sessions.role_of), since a session that ended in a pane is in
   no list.
   THE TARGET is read widely: the start of the id or of the session id, or a part of the name. `stop` takes the start
   of the id alone, and every verb its FIRST argument: what follows it is not judged.
   REFUSED WHATEVER THE LIST SAYS, on every day alike: a target that cannot be read (a variable that the command does
   not set, a loop's), in a script too for claude's own verbs. The words: name the id outright. For background.py in a
   script a role that cannot be read passes, since the second place holds it.
   REFUSED, AND SAID SO: the list cannot be read, or a project in `projects` cannot (its roles' names are unknown). This
   one read has 5 seconds, not role_sessions' 15: the hook itself has 15.
   WHAT PASSES: `claude logs`, `claude agents`, `background.py running` (reads); `background.py start` (it refuses a
   running session); the caller's own sessions; a session with no role's name.
2. background.py ITSELF: `stop`, `type`, `screen`, `view` and `resume` refuse when `config.session_role()` names a role
   and it is not the session's own: exit 4, said as what it is. agents.sh, agents-morning.sh and term.sh say that too,
   and not "words are standing in its prompt"; term_send's /exit gives the stop's exit back. launchd's jobs, the
   reviewer's terminal and the panes' views carry no role (term.sh's TERM_DROP). A role's own finish names itself.

WHAT STAYS POSSIBLE, as the item says: the reviewer in a terminal of their own (`agents.sh --resume` too); the watch; a
role's own finish; a role stopping a test session it started, one that has no role's name, by its id.

A COST, in REFERENCE: the reviewer's `!` command in a role's pane carries that role, and is refused in the second place.

## With this touch of the guard, each a commit of its own

- #2404's two LOWs: a draft whose first line is blank, read by the box down to its rule, in `words` and in in_prompt;
  the night run's count at the plan's limit, a role left open not taken off twice (both lines). Its NOTE 1: the comment.
- The drill's five GREEN rows (notes/reviews/mutation-drill-2026-12-24.md): each line goes when rule 45's replay shows
  nothing changed; else the form that changed becomes its test. Its three selections widened.
- #2385's LOW 1, and what Board #184 answers.

## Files

- mishmeret/role_guard.py, mishmeret/background.py, mishmeret/role_sessions.py (the list's time given)
- mishmeret/agents.sh, mishmeret/agents-morning.sh, mishmeret/agents-lib.sh, mishmeret/term.sh
- .claude/skills/guard-measure/rules.py (RULES), .claude/skills/mutation-drill/manifest.json, overrides.json
- tests/test_guard.py, tests/test_background.py
- docs/REFERENCE.md, mishmeret/skills/mishmeret-sessions/SKILL.md
- notes/role-sessions/mutations.json, notes/background/mutations.json
- notes/PLAN-181.md, notes/LOG.md, notes/STATE-mishmeret-builder.md

## The measure

- Rule 45 on every recorded command, each as the role that ran it, the sessions given as a stand-in in which every role
  has one in the background: the dearest case. Each newly refused command is read. A second run with none: only targets
  that cannot be read.
- Each rule RED with it taken out. A `claude` that hangs: the refusal is said inside the hook's time.
- Live, with two placeholder roles as in the last trial, from the one's environment at the other: stop, type, resume,
  `agents.sh --restart`, a script with `claude stop "$1"`, and agents-morning.sh, whose words are read; each refused,
  its own finish still working.
