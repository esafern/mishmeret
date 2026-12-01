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

THE REVIEWER'S WORDS for the `.claude/` files (lanes.txt makes `.claude/` the operator's): "yes go ahead", typed in
mishmeret-builder's own session on 2026-12-01, in answer to its question whether to build Mishmeret's own finish now
(the log's M32, 15:56). Each `.claude/` commit carries them as `--because`.

## The review (mishmeret-verifier, notes/reviews/own-finish-2026-12-01.md: READY ONCE REVISED) and the answers

- MEDIUM 1, the watch types `/finish-and-exit` again on every pass while a role stays due (own/repeat.py: two passes,
  two typed). ANSWERED IN CODE (c): the watch types a role's finish once a session - the session's id written to
  `<state_dir>/<role>.finish-typed` when it types, and a pass that finds the same id there types nothing and says so.
  A role whose finish did not end with its sentence stays up for the reviewer, not typed at again. (a) THE LANDING
  STEP: a role lands its own notes from its worktree (`land.py land ROLE notes`) - BRIEF-mishmeret-operator.md:18, "A
  LANDING is its own role's"; the verifier's brief (:36-37) and the architect's (:35), which still say
  mishmeret-operator lands them, are changed to that. A builder's piece in flight stays on its branch, named in its
  state. (b) THE ORDER AT THE MERGE: this branch (the code, the command files, the hook's shim, the Stop entry, the
  briefs) merges first, and the watch still finds no `night.finish_exit_command`. The two keys come in mishmeret-operator's
  pin bump to this branch's code commit, in the same commit as the pin, as step 1's settings lines did, so the watch
  never types a finish before it types only once a session. A role running at that bump was started before the Stop
  entry, and whether a running session takes a new Stop hook is unmeasured. At worst the watch types its finish once,
  the role says its sentence, nothing clears it, and the reviewer or operator types `/clear` and `/exit` once.
- NOTE 1, the keys turn on more than the watch: agents-morning.sh's night run types `night.finish_exit_command` (:228)
  and its morning run `night.finish_command` (:493). Neither is installed for Mishmeret (launchctl lists only
  com.mishmeret.agents-watch); installed, each types its finish as in the first project. Under "What it costs".
- NOTE 2: the reviewer's words recorded above.
- NIT 1: the test takes each sentence from role_usage.CLOSING.

## Files

- `mishmeret/agents.sh`: the watch's finish typed once a session (MEDIUM 1).
- `.claude/commands/finish.md`, `.claude/commands/finish-and-exit.md`: the first project's steps in Mishmeret's terms -
  its own records (each role's state and log, README.md and LESSONS.md, each brief), its own Board
  (`.claude/board/board.py`) and land.py; the closing sentence last.
- `.claude/hooks/finish_hook.py`: the shim, as board_hook.py's ("reports").
- `.claude/settings.json`: `Stop` naming it, as the first project's.
- notes/BRIEF-mishmeret-verifier.md, notes/BRIEF-mishmeret-architect.md: each role lands its own notes.
- `tests/test_sessions.py`: the watch's case "its finish typed once a session" - red with the mark's check taken out.
- `tests/test_own_project.py`: one test - the shim, the Stop entry and both command files there, each command file
  ending with its CLOSING sentence, and each finish key the config names joined to its file - red with each part
  taken out.
- README.md (the watch's finish typed once a session); notes/LOG.md, notes/STATE-mishmeret-builder.md.
- At the pin bump, mishmeret-operator's: `.claude/mishmeret.json`'s pin and `night.finish_command` `/finish`,
  `night.finish_exit_command` `/finish-and-exit`.

## The choices

- D1. The first project's four parts, copied - the same command names, so the reviewer types the same words in either
  project.
- D2. The command files carry the shared steps; what is a role's own (its state file's size, what its log holds) stays
  in its brief, which each step names.
- D3. The Stop entry is live from the merge (roles start in the main clone, whose `.claude/` is the project's); the
  keys from the pin bump (MEDIUM 1's order).

What it costs: a Stop hook run at each turn's end of every Mishmeret session (the first project's: silent, never
blocks). With the keys, the night and morning runs can type their finishes too, once installed (NOTE 1). A role
whose finish did not end with its sentence is left up, a next.log line each pass, until the reviewer acts. Not
covered: a role outside its pane (this role's sessions) - finish_hook needs a pane, and the watch makes a pane and
types nothing (the next piece, unchanged). `setup_project.py` writes none of the four parts for a new project: by
hand, as the first project's were - noted, not built here.
