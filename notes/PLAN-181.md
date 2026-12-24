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
   WHAT PASSES: `claude logs`, `claude agents`, `background.py running` (reads); the caller's own sessions; a session
   with no role's name. (`background.py start` passed here until #185 A, below.)
2. background.py ITSELF: `stop`, `type`, `screen`, `view` and `resume` refuse when `config.session_role()` names a role
   and it is not the session's own: exit 4, said as what it is. agents.sh and agents-morning.sh say that too, and
   not "words are standing in its prompt". A stop that failed for another reason is not said by term_send: its caller
   looks whether the role left, and --restart names one that did not. launchd's jobs, the reviewer's terminal and the
   panes' views carry no role (term.sh's TERM_DROP). A role's own finish names itself.

WHAT STAYS POSSIBLE, as the item says: the reviewer in a terminal of their own (`agents.sh --resume` too); the watch; a
role's own finish; a role stopping a test session it started, one that has no role's name, by its id.

A COST, in REFERENCE: the reviewer's `!` command in a role's pane carries that role, and is refused in the second place.

## A session under another role's name (Board #185 A)

The reviewer's answer: "the guard refuses starting a session under another role's name". The guard and git's hooks take
a session's role from that name. In the same function: `claude ... --agent ROLE` (or `--agent=ROLE`; each one given),
`pi ... --role ROLE`, and `background.py start ROLE [ARG...]`, whose ARG can be words for the new session. Refused for
any role but the caller's own, the other projects' roles too, and for a name that cannot be read, in a script too; but a
script's `background.py start "$1"` passes, since that is how agents.sh starts a role for the watch, the reviewer or an
operator.
Claude Code finds an agent by its exact name (tried: another case is "not found"), so the name is compared as it is.

ON THE RECORD, read by the guard's own reader: the first project's operator started its builder's agent for bench tests
(26 runs of 8 forms): refused now, a bench's session takes an agent that is no role's. This builder started another
project's builder once, and that still passes: the project is not in Mishmeret's `projects`, so its roles are not known
here. The probes under names of their own pass.

## With this touch of the guard, each a commit of its own

- #2404's two LOWs: a draft whose first line is blank, read by the box down to its rule, in `words` and in in_prompt;
  the night run's count at the plan's limit, a role left open not taken off twice (both lines). Its NOTE 1: the comment.
- The drill's five GREEN rows (notes/reviews/mutation-drill-2026-12-24.md): no line goes. Each changes what
  its own reader reads, and another reader does the same work in the rule's answer. Three (g2, r5d, r5e) were taken out
  one by one on the recorded commands they can change: no decision changed; r5d and r5e together, one did. The other two
  were not replayed so. Each has its case at its reader, in tests/test_env_gap.py. Its three selections widened.
- #2385's LOW 1, and what Board #184 answers.

## Files

- mishmeret/role_guard.py, mishmeret/background.py, mishmeret/role_sessions.py (the list's time given)
- mishmeret/agents.sh, mishmeret/agents-morning.sh, mishmeret/agents-lib.sh
- .claude/skills/guard-measure/rules.py (RULES), .claude/skills/mutation-drill/manifest.json, overrides.json
- tests/test_guard.py, tests/test_background.py, tests/test_env_gap.py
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
  its own finish still working. (Run on 9a6af7fc, before #185 A's rule.)

THE BUILD'S RUN OF RULE 45, 94c556b7 against main 3bdd7ab1: of 337,677 commands, the 24,442 different ones that hold a
word a changed line reads (claude, pi, background.py, a script, TMUX_TMPDIR), each as the role that ran it, every role
in the background. 32 newly refused, each read; none newly let through; no fault.
- 26, `claude --agent <the first project's builder>` by its operator, for a bench: #185 A's named cost.
- 6, a name or a session in a variable: a loop over `--agent $r`, a bench's script with `--agent "$AGENT"` (2), and
  loops over `claude rm $s`, `claude stop $i` and `background.py stop $r`.
The suite on 94c556b7: 664 passed, 0 failed. notes/role-sessions/mutations.json: 56 rows, 56 RED. The drill's eight rows
by their manifest selections: RED. (94c556b7 is the last of the build's parts; e06c01a7 is the same tree in one commit.)

## From the verifier's check (NOT YET at e06c01a7, #2427), built at dc3df3cd

- MEDIUM 1: a line continued by a backslash is read on in `_no_redirects`, as the mask has it; so guard.scripts reads
  `python3 \` and its script on the next line too.
- MEDIUM 2: behind `xargs` a target is one that cannot be read, `background.py`'s role too; `claude daemon stop` and
  `uninstall` end every background session, and are judged as `respawn --all` is.
- LOW 1: this plan said that term_send gives the stop's exit back; it does not, and the words are gone.
- LOW 2: a removal written in a function is read where it stands: a line in REFERENCE.
- LOW 3: `claude --name ROLE` (`-n`) is refused where it can be read: the watch finds a role by that name.

THE ROUND'S MEASURE: the suite 664 passed, 0 failed; 64 rows, 64 RED. Rule 45, e06c01a7 against dc3df3cd, on the 1,046
different recorded commands that hold a line continued, or xargs, `daemon`, a name or `background.py` beside one of the
programs: no answer changed.
