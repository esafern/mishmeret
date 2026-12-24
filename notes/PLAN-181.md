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
work and authority, so it is built.

No role on the record runs `agents.sh` or `agents-morning.sh` to stop or type into others: they open the window, start a
role, or install a job. (Counted without the runs that set MISHMERET_CONFIG or TMUX_TMPDIR, which are tests.)

## The design

Two places, since a command's text shows only what is typed.

1. THE GUARD, `session_refusal(command, cwd, role)`, for `claude stop|kill|rm|attach|respawn` and `background.py
   stop|type|screen|view`, at a command's place, behind the wrappers the guard already reads (PREFIX), in `bash -c`, and
   one level into a script.
   - The sessions are read once, by `claude agents --json --all` (0.06 s today), and only when a command has the form. A
     role's session is a background one whose name is a role's, `-N` after it or not: this project's roles, and those of
     the projects in `projects`.
   - None but the caller's own: nothing is refused. So nothing changes while no project has the key.
   - The target is read as Claude Code reads it: the id or the start of it, the session id, or a part of the name. It
     is refused when it can be another role's. `respawn --all` is refused when there is one at all.
   - A target that cannot be read (a variable the command does not set) is refused while another role has such a
     session; the words say to name the id. In a script it is let through: the second place holds it.
   - The list cannot be read: refused, and said.
   - `claude logs`, `claude agents` and `background.py running` only read, and pass. `background.py start` and
     `resume` pass: they act on no running session (they refuse one), and `agents.sh ROLE` is every role's.
2. background.py ITSELF: `stop`, `type`, `screen` and `view` refuse when `config.session_role()` names a role and it is
   not the session's own. So a script, `agents.sh --restart`, `--watch` or `--night` run from a role's session reaches
   no other role's, whatever the text said. launchd's jobs, the reviewer's terminal and the panes' views carry no
   role (term.sh's TERM_DROP). A role's own finish names itself.

WHAT STAYS POSSIBLE, as the item says: the reviewer in a terminal of their own; the watch; a role's own finish; a role
stopping a test session it started, one that has no role's name.

A COST: the reviewer's `!` command in a role's pane carries that role, and is refused in the second place.

## With this touch of the guard

- The drill's five GREEN rows (notes/reviews/mutation-drill-2026-12-24.md): each line goes when rule 45's replay shows
  nothing changed; else the form that changed becomes its test. Its three selections widened.
- #2385's LOW 1, and what Board #184 answers.

## Files

- mishmeret/role_guard.py, mishmeret/background.py
- .claude/skills/guard-measure/rules.py (RULES), .claude/skills/mutation-drill/manifest.json, overrides.json
- tests/test_guard.py, tests/test_background.py
- docs/REFERENCE.md, mishmeret/skills/mishmeret-sessions/SKILL.md
- notes/role-sessions/mutations.json, notes/PLAN-181.md, notes/LOG.md, notes/STATE-mishmeret-builder.md

## The measure

- Rule 45 on every recorded command, the running sessions given as a stand-in in which every role has one in the
  background: the dearest case. Each newly refused command is read. A second run with none in the background: 0 changed.
- Each rule RED with it taken out.
- Live, with two placeholder roles as in the last trial: stop, type and `agents.sh --restart` from the one's
  environment at the other, refused in both places; its own finish still works.
