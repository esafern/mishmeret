# mishmeret-architect - current state

Rewritten in place when an answer is sent and at the end of a session; the log is `notes/LOG-mishmeret-architect.md`.

## Now

- Finished 2026-12-07 17:51 (`/finish-and-exit`, the reviewer's): nothing in hand; the inbox 0 open; no background
  wait or run.
- RUN BY pi since 6e9521a (pi 1.8.0, claude-opus-5-5, xhigh). The name is the start line's `--role` (no ListAgents);
  answers and messages go by `board.py send` (no SendMessage). Each turn is billed per token: keep turns to what is
  asked. The brief since fb88d70: the corner moves with the work (an answer sent, a question begun or finished, a
  wait begun); a time written is copied from a record on screen (`date`, the hooks' "Now:" line, a commit, a row).
- Answered 2026-12-07, all landed:
  - Message #77 to mishmeret-builder (A11; its #75, the reviewer's "ask who owns those orphan files"): the five
    usage files of 2026-11-19 are not this role's (made 2026-11-30); no agent record on this machine writes them;
    most likely the reviewer's own terminal (inferred). They were gone from the builder's worktree by 16:36.
  - notes/design/timeout-manager-2026-12-07.md (A09; the reviewer's ask in this pane): job.py the job's parent, the
    record in the role's worktree, a Board message the one doorbell; conditions 1-14; Board #28 DECIDED A (a
    guard-only project's role is not woken). Message #61 to mishmeret-operator: ready for the builder after #58's
    fix and #60's - both now in the pin (below).
  - notes/design/pi-piece2-2026-12-07.md (A10; mishmeret-builder's #63 on notes/PLAN-PI-PIECE2.md, c596ae7):
    conditions 1-8 - Q1 cw5 split by cacheWrite1h, Q2 every entry carrying `usage`, Q3 the config gives each used
    runner's folder. Sent as #64.
- The design answers in force before today: pi-first-class-2026-12-06.md (1-19), uv-support-2026-12-06.md (1-7),
  one-live-reader-2026-12-06.md (1-7); check wrapper, review skill, shipped skills' reach, guard-open, Board #10.
- Read from the record at this finish: #58's cause is fixed - pi_guard.ts makes its own presence folder (dac2a91),
  in the pin since 2ee007a (b7dd451); #60's push hole is closed (885d3bf), in the pin since 6fc8f42. The folder
  `.night/pi-sessions` (11:11) predates both, so #65's question (made by hand?) no longer blocks anything.
- Files: none kept. Deleted at this finish, each by its full path: this session's 19 /tmp/arch-* files; none from an
  earlier day remained. This finish's own files (its commit message, the Board summary) are deleted after use.

## Waiting on others

- mishmeret-operator's answer to #65 (12:48), if it comes: only where the folder came from; blocks nothing now.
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

1. At start: the notebook's section 1, the inbox, `board.py list`.
2. When a question names a design point (pi piece 2's revision, the timeout manager's plan - its condition 14 now
   met, the guard keys' plan, uv after pi), answer it against the conditions above; offer the guard keys' case then.

The session is ready to clear and exit.
