# Mishmeret's own finish: its roles cleared and exited, by their own sentence and by the watch

The reviewer, 2026-12-01 ("yes go ahead"), on mishmeret-verifier's NOTE at its first start (the log's M32, 15:51).

## The case

Step 3 of notes/PLAN-RELATIONSHIPS.md (Mishmeret's own operator, verifier and architect) set up starting each role,
not finishing it. Mishmeret's own project lacks all four of the finish parts the first project has:

| Part | the first project | Mishmeret's own project |
|---|---|---|
| `night.finish_command`, `night.finish_exit_command` in its config | `/finish`, `/finish-and-exit` | none |
| `.claude/commands/finish.md`, `finish-and-exit.md` | both | no `.claude/commands/` |
| `.claude/hooks/finish_hook.py`, the shim | yes | no |
| `Stop` in `.claude/settings.json`, naming it | yes | no `Stop` |

What it does live: the watch started mishmeret-verifier at 15:49:22 (next.log, "started in %5 (with
mishmeret-builder)"), its policy `with mishmeret-builder`. Once the builder is down, the verifier is due its finish, and
each pass then logs "due its finish (...), but the config names no night.finish_exit_command - nothing typed"
(agents.sh:248-249); the verifier stays up. And a role that ends its session as its brief says ("The session is ready
to clear and exit." - the operator's, verifier's and architect's briefs; "The session is ready to clear." - the
builder's) is cleared by nothing: no Stop hook runs finish_hook.py.

THE MEASURE, on a prototype (a scratch copy of Mishmeret's own `.claude/` with the four parts; the pinned tree,
5e1a1f8; stub tmux and claude; never the live Board or tmux):
1. the watch's pass, the verifier due its finish (the builder's session ended): without the keys, "nothing typed"; with
   them, `/finish-and-exit` typed into its empty prompt;
2. the Stop hook through the shim, the verifier's turn ending with the sentence and a pane: `agents.sh --next
   mishmeret-verifier PANE exit` started; with no pane (a session outside tmux, as this role's), nothing started.

THE MEASURE'S RESULT (2026-12-01 15:56; the scratchpad's own/measure.py: Mishmeret's own `.claude/` copied at d863cc4,
its Board set to a scratch one; the pin 5e1a1f8's agents.sh and finish_hook.py; the hook's shim board_hook.py's with
its name changed):
1. without the keys, next.log "due its finish (mishmeret-builder is not running), but the config names no
   night.finish_exit_command - nothing typed", nothing typed; with them, "its finish typed (mishmeret-builder is not
   running)", and tmux got `send-keys -t %5 /finish-and-exit Enter`.
2. with TMUX_PANE %5 and the sentence "The session is ready to clear and exit.": `/clear` and `/exit` typed into %5
   (agents.sh --next, detached). Its next.log line says the pane was not back at its shell a minute after `/exit`,
   because the stub always answers `node`. Without a pane, nothing ran (no next.log line, no tmux call).

No design question for mishmeret-architect: each part is the first project's, copied (D1).

## Files

- `.claude/mishmeret.json`: `night.finish_command` `/finish`, `night.finish_exit_command` `/finish-and-exit`.
- `.claude/commands/finish.md`, `.claude/commands/finish-and-exit.md`: the first project's steps in Mishmeret's terms -
  its own records (each role's state and log, README.md and LESSONS.md, each brief), its own Board
  (`.claude/board/board.py`) and land.py; the closing sentence last.
- `.claude/hooks/finish_hook.py`: the shim, as board_hook.py's ("reports").
- `.claude/settings.json`: `Stop` naming it, as the first project's.
- `tests/test_own_project.py`: one test - the four parts there and joined (each command file's sentence the one
  finish_hook reads for it) - red with each part taken out.
- notes/LOG.md, notes/STATE-mishmeret-builder.md.

Not changed: Mishmeret's code (finish_hook.py, agents.sh: each is the first project's, measured there); the pins (the
four parts are read through the pin Mishmeret already has, 5e1a1f8).

## The choices

- D1. The first project's four parts, copied - the same command names, so the reviewer types the same words in either
  project, and no code change.
- D2. The command files carry the shared steps; what is a role's own (its state file's size, what its log holds) stays
  in its brief, which each step names. The builder's piece in flight stays on its branch, named in its state - the
  first project's "nothing unlanded" is for notes.
- D3. Live from the merge: the main clone's `.claude/` is the project's; a session reads its settings at its start, so
  a role started before the merge is finished by hand once.

What it costs: a Stop hook run at each turn's end of every Mishmeret session (the first project's: silent, never
blocks). Not covered: a role outside its pane (this role's sessions) - finish_hook needs a pane, and the watch makes a
pane and types nothing (the next piece, unchanged). `setup_project.py` writes none of the four parts for a new project:
by hand, as the first project's were - noted, not built here.
