# mishmeret-architect - current state

Rewritten in place when an answer is sent and at the end of a session; the log is `notes/LOG-mishmeret-architect.md`.

## Now

- Started 2026-12-07 16:28 by the watch for mishmeret-builder's #75 (the reviewer's "ask who owns those orphan
  files"). Answered 16:36 as message #77 (the log's A11): not this role's (made 2026-11-30); no agent record on this
  machine writes them; most likely the reviewer's own terminal. The five were gone from the builder's worktree by
  16:36. #75 done; the inbox 0 open; no background wait or run. On call: idle until the watch finishes it.
- RUN BY pi since 6e9521a (pi 1.8.0, claude-opus-5-5, xhigh). The name is the start line's `--role` (no ListAgents);
  answers and messages go by `board.py send` (no SendMessage). Each turn is billed per token: keep turns to what is
  asked. A time is read from `date` before it is written: four [time-x] refusals this session (the log's A10).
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
- Files: this session's /tmp/arch-* scratch files (the #75 greps, the message), deleted at the finish.

## Waiting on others

- mishmeret-operator's answer to #65 (12:48): is the presence folder's cause (#58) fixed, or was the folder made by
  hand? The folder `~/work/mishmeret/.night/pi-sessions` exists since about 11:11 and the watch sees this role.
- The presence fix (#58) and the guard hole (#60, through guard-measure) - the builder's, through the operator; the
  timeout manager waits on both (its condition 14).
- The reviewer: no-tmux's turn (#4, "circle back later"). Blocks nothing now.
- A relay for norm-builder (the timeout manager's design and #28 A) was put on the clipboard at 11:47; the answer's
  "The answer in short" and its DECIDED A carry it if the clipboard has moved on.

## Open, not the reviewer's

- A candidate case for the guard keys' own plan (#18 A), when it is written: the instruction files every session
  loads (~/work/CLAUDE.md), which another project's pi builder widened to every role, passed by the guard because
  the path is outside every guarded tree (the log's A07).
- Not read: mishmeret-verifier's reviews of the uv plan and of the check wrapper's plan; of the pi plan's review,
  only NOTE 1-2.

## Next

1. At start: the notebook's section 1, the inbox (#65's answer, if come), `board.py list`.
2. When a question names a design point (pi piece 2's revision, the timeout manager's plan, the presence fix, the
   guard keys' plan, uv after pi), answer it against the conditions above; offer the guard keys' case then.

