# A project with sessions and no Board starts its roles: READY TO LAND

mishmeret-verifier, 2026-12-26. Branch builder-boardless-start at 8fd30b93c31c21df55fa1b9c5c9aeabd30e261e0 (#2787), one commit on main
c23b60ad: the mend of #2782's MEDIUM and LOW.

**Verdict: READY TO LAND.** The case is cured, in every start that I ran. Beside it, one MEDIUM that main has too and that this
piece need not carry; one note, one nit.

## The case, run

A placeholder project made by `setup_project.py --sessions --write`, its own scripts, a real tmux on a folder of its own, a stub
`claude`; main and the head side by side.
- MAIN: `agents.sh`, a start by name, `--resume`, `--restart`, `--restart --no-fence` and the morning's start each end 1, "nothing
  started", and no tmux server is made. THE HEAD: each starts its roles. `--resume` with a last session kept resumes that session; a
  start after the tmux server was killed starts both.
- The same runs at the head in a project that has a Board part start the same sessions with the same words.
- `--next` was not seen to its end: my stub lists no running session, so it waited past my 75 s, with a Board as without. A project
  as the setup leaves it has no Stop hook to call it.

## What now loads (the request's question)

65 commands of the package's scripts were compared, main against the head, in that project (six with the keys `fence` and `cpu_watch`
added). 15 differ, by these:
- hand.py: `--check` stops at the landing part instead; `--ask` ends 0; run with no option it opens no door and waits. The scripts
  call it only for a role with a door.
- cpu_watch.py: says that the config does not name it, rc 1, where it had a traceback, rc 1.
- role_sessions.py and role_usage.py: work, where they stopped. That is the mend.
- role_guard.py: a write or a commit message with a `#N` in it is judged, where main's guard failed. See the MEDIUM.
- board_server.py: stops with other words (the nit).
- Not among them: board.py (14 commands), board_hook.py (six events, `--core`, `--brief`), statusline.py, finish_hook.py: the same status and words.

## MEDIUM, on main as at this head: with the guard alone, every write that holds a `#N` is refused

A project set up by the documented command WITHOUT `--sessions` has neither part, so board.py still stops at its import.
role_guard.py's board_state imports it before it asks whether there is a Board, and outside its `try`. So the guard fails on any text
that its number check reads, and a guard that fails refuses.
- RUN through the project's own installed hook, for a role and for the operator: a Write of "Fixes #12." and `git commit -m 'Fixes
  #12'` are each refused, "[guard-fault]: the guard itself failed (ConfigError ... no board part ...) - nothing was checked, so nothing
  runs; tell the-book-operator". The same with no number: let through.
- HOW OFTEN: of 6,000 commands drawn from the 252,161 different ones on the record, 452 fail so. These projects write Board numbers
  all day; one with no Board would meet it at each issue or pull request that it names.
- SINCE cb59e9f5 (12-17), the number check; its parent lets them through. notes/PLAN-ID-AHEAD.md promises the case: "No Board
  configured ...: nothing refused, no fault". I passed that build without running it.
- No live project meets it: the three have a Board. The README offers the guard alone as a way in, with that command; the next
  project to take it does.
- TRIED on a copy, one line: `import board` moved inside board_state's `try`, which already takes a ConfigError as "no Board".
  The six calls that I put to the hook pass, the 6,000 give no fault, tests/test_guard.py and tests/test_config.py pass (167).
- IF NEVER FIXED: a new project's roles cannot write or commit a text that names an issue, and are told that the guard is broken.

A piece of its own, before the journal's; this one lands without it.

## Note and nit

- NOTE: `cpu_watch.py --check` and, in a project with landing, `hand.py --check` now pass with no Board; the import had stopped
  them. So `--install-cpu-watch` would install a job that fails each minute into its log, and `--install-hand` a hand that can
  land nothing.
  No project has either key without a Board. At the next touch, each check reads `board.board_dir()`.
- NIT: board_server.py "still stops with the sentence" only where the roles' names share a prefix. In this project it says "every
  role's name must be one prefix and its short name". Nobody starts it there.

## The checks

- THE SUITE on a copy, in four parts at once: 139 + 225 + 215 + 231 = 810 passed.
- THE ROWS: n19 is RED by the new test (the first start, "nothing started"), n20 by test_config.py's (board_server's sentence), each run
  under each of the two files alone; the other file is green for it, so the manifest needs both, and names both. No other stored
  row's old text holds a name that the change touches.
- THE LOW: test_own_project.py before test_shipped_skills.py is red on main (1 failed, 22 passed) and passes at the head; both orders 23.
- THE RE-WRAPPED PLAN: no word differs (`git diff --word-diff`).
- THE PARTS (R64): the mend and its test, the LOW, the rows, the manifest, the plan's section: all in the diff. Nothing owed.
- NO TEST IS GONE by name: main's 809 and the new one.
- Net code: board.py +1 line (one added, one rewritten), its comment +2. R5: config.lacking asks the same question of a config;
  the code around it asks by membership, as this does, so no finding.

## Not checked

- A role in the background, a role run by pi and WezTerm in such a project. The installs under launchd: read, not run.
- A landing with no Board, run: only a role's own session may. Read: its hold is refused, "the Board refused the hold", as on main.
