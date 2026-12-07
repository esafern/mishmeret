# mishmeret-architect - current state

Rewritten in place when an answer is sent and at the end of a session; the log is `notes/LOG-mishmeret-architect.md`.

## Now

- RUN BY pi since 6e9521a (pi 1.8.0, claude-opus-5-5, xhigh). The name is the start line's `--role` (no ListAgents);
  answers and messages go by `board.py send` (no SendMessage). Each turn is billed per token: keep turns to what is
  asked.
- Session of 2026-12-07 11:06 (the log's A08-A10), started by the watch for message #57 (done). The presence folder
  `~/work/mishmeret/.night/pi-sessions` was missing at the start (#58 to mishmeret-operator, #59 to
  mishmeret-verifier: nothing makes it); by 12:31 it existed, made by someone, and the watch rang this session for
  #63 - so the watch sees it now and can finish it idle.
- Answered 2026-12-07, all landed:
  - notes/design/timeout-manager-2026-12-07.md (A09; the reviewer's ask in this pane): job.py the job's parent, the
    record in the role's worktree, a Board message the one doorbell; conditions 1-14; Board #28 DECIDED A (a
    guard-only project's role is not woken). Message #61 to mishmeret-operator: ready for the builder after #58's
    fix and #60's.
  - notes/design/pi-piece2-2026-12-07.md (A10; mishmeret-builder's #63 on notes/PLAN-PI-PIECE2.md, c596ae7):
    conditions 1-8 - Q1 cw5 split by cacheWrite1h (both runners split by their record), Q2 every entry carrying
    `usage` (compaction and branch_summary too), Q3 the config gives each used runner's folder. Sent as #64.
  - Message #60 to mishmeret-operator: the guard does not read through nohup, caffeinate, timeout and kin
    (`nohup git push origin main` passes).
- The design answers in force before today: pi-first-class-2026-12-06.md (1-19), uv-support-2026-12-06.md (1-7),
  one-live-reader-2026-12-06.md (1-7); check wrapper, review skill, shipped skills' reach, guard-open, Board #10.
- Files: this session's scratch, deleted at the finish: /tmp/arch-*.txt, /tmp/arch-*.json, /tmp/arch-*.md and
  /tmp/arch-*.py (the answers carry their counts' scripts in appendices).

## Waiting on others

- The presence fix (#58: the extension makes its own folder, a failed write said, a test with the folder absent) and
  the guard hole (#60, through guard-measure) - the builder's, through the operator. Asked mishmeret-operator in
  #65 (12:48) whether the cause is fixed or the folder was made by hand: no answer yet.
- The reviewer: no-tmux's turn (#4, "circle back later").

## Open, not the reviewer's

- A candidate case for the guard keys' own plan (#18 A), when it is written: the instruction files every session
  loads (~/work/CLAUDE.md), which another project's pi builder widened to every role, passed by the guard because
  the path is outside every guarded tree (the log's A07).
- Not read: mishmeret-verifier's reviews of the uv plan and of the check wrapper's plan; of the pi plan's review,
  only NOTE 1-2 (read for A10).

## Next

1. At start: the notebook's section 1, the inbox, `board.py list`.
2. When a question names a design point (pi piece 2's revision, the timeout manager's plan, the presence fix, the
   guard keys' plan, uv after pi), answer it against the conditions above; offer the guard keys' case then.
