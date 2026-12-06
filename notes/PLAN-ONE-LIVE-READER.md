# One reader of the running sessions

The reviewer, 2026-12-06, in mishmeret-architect's pane: "4 places read which sess are runn - should be factored into
one". The shape is mishmeret-architect's notes/design/one-live-reader-2026-12-06.md (421df20, conditions 1-5), taken
whole. Its turn, the reviewer's: "After LOW 1, before pi" (message #49). pi's rows join this reader in pi's first
piece, not here.

## The case

Measured 2026-12-06 22:35, read-only, on this machine's running sessions:
- `claude agents --json` lists 9 rows; with `--all`, 24. The 15 extra are completed background sessions (12 `done`,
  3 `stopped`), one named as a role (the first project's girsa-architect). role_sessions.py and keepalive_due.py read
  with `--all`, so a role whose latest transcript is such a session reads as running: agents.sh would never start
  it ("running elsewhere"). Latent today (the design's item 1), as the architect found.
- Four readers, four answers to a list that cannot be read: agents-lib.sh's role_info prints `absent - -`, the same as
  not running; board.py's live_agents returns [], nobody running; role_sessions.py warns and counts none running;
  keepalive_due.py raises. Read as nobody running, the morning run's step 1 says "No role session is running" and
  runs `bash agents.sh` (agents-morning.sh:471-473), whose resume check reads none running either; and the page
  shows every started role "Gone" (my state's Open list, since 12-01). Read from the code, not run.
- `claude` found two ways (PATH alone in three, `which` else `~/.local/bin/claude` in one); timeouts none, 15 s, 30 s.

## Files

- `mishmeret/role_sessions.py`: `running()`, the one call - `claude` by `which`, else `~/.local/bin/claude`; one
  timeout (15 s); no `--all`; a non-zero exit, a parse failure or a non-list raises `Unreadable`. `live_sessions()`
  and `role_info()` on it; `role_sessions.py --running ROLE` prints `status sessionId pid`, `absent - -`, or
  `unknown - -` with exit 1.
- `mishmeret/agents-lib.sh`: `role_info` calls `role_sessions.py --running`. A caller comparing to `absent` takes
  `unknown` as running: it waits or does nothing (the night run's loop, the waiting-for check, the morning's
  busy_ones); its sid and pid are `-` (the watch's finish: "its session could not be read - nothing done").
- `mishmeret/agents-morning.sh`: step 3 names an unread role as such, not "started again in a new session".
- `mishmeret/board.py`: `live_agents()` returns `running()` and raises; `due()` says so, and `board.py due` exits 1
  with the reason on stderr - the watch's existing "board.py due failed", nothing started or finished that pass;
  `session_of_role()` gives None (a landing's row kept without its session, never refused after the landing).
- `mishmeret/board_server.py`: `Live` keeps the last states read when the list cannot be read, said on stderr.
- `mishmeret/keepalive_due.py`: `running()`; its failure is the existing KEEPALIVE CHECK FAILED, exit 0.
- `tests/test_sessions.py`: condition 1, a search of mishmeret/ for any other `claude agents` call (its own pattern
  shown to match the old forms); condition 2, a stub listing a completed background row only under `--all`;
  condition 3, three stubs that cannot be read (exit 1, not JSON, an object) through every caller; the watch's case
  "the running sessions unreadable"; the keepalive and E26 tests moved to the new forms. Condition 5: stub `claude`.
- `notes/one-live-reader/mutations.json`: the mutation rows.

## Not changed, named

- agents.sh's resume (`role_sessions.py ROLES`): with the list unread it still warns and counts none running (the
  design's condition 3, "role_sessions still warns"), so `bash agents.sh` may start a role that runs outside tmux, as
  today. Making it refuse to start would be a change of behavior beyond the design: put to the architect, not built.
- #47's two watch faults (`at_shell` naming the pane's shell while a pager runs; `start_bounded`'s stamp before the
  start) are not readers of the running sessions: a different piece, turn not set. Nor O06's `_new_work`.
- The busy correction and the kind filter stay where they are (condition 4); `due()` keeps the raw status.

## The measure (on the prototype, before the plan's review)

- The suite: 257 passed (main a3e71ff plus this prototype).
- Mutations r1-r10 (`python3 -I <guard-measure>/mutate.py <worktree> mishmeret/role_sessions.py
  notes/one-live-reader/mutations.json <scratch> -- tests/test_sessions.py -k "one_function or completed_background
  or never_none or watch_starts or keepalive_check_says or share_one_clone" -q -x`, a Python with pytest): BASELINE
  passed, each RED - r1 a second call (keepalive_due's old one), r2 `--all` again, r3 the exit status unread, r4 a
  non-list taken, r5 unknown printed as absent, r6 `board.py due` uncaught, r7 the page emptied, r8 the landing's
  lookup raising, r9 the resume's failure silent, r10 the morning's unknown line dropped (r10's test reads the
  script's text, not a run).
- Timed, the live list, three runs each: `role_sessions.py --running` 0.15-0.17 s; the old role_info pipe 0.11-0.16 s.
  About 0.05 s more a call, for the one reader's import.

## Its costs

- role_info starts Python with role_sessions' imports: about 0.05 s a call (above), at most a role's count of calls a
  night-run pass.
- `unknown` is a new status word for the shell; every caller of role_info was read for it (above).
- A list unreadable at the first read leaves the page with no states until a read succeeds.

## When it is done

Landed; each project's pin past it; pi's first piece adds its rows to `running()`.
