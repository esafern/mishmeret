# mishmeret-architect - current state

Rewritten in place when an answer is sent and at the end of a session; the log is `notes/LOG-mishmeret-architect.md`.

## Now

- RUN BY pi since 6e9521a (pi 1.8.0, claude-opus-5-5, xhigh). The name is the start line's `--role` (no ListAgents);
  answers and messages go by `board.py send` (no SendMessage). Each turn is billed per token: keep turns to what is
  asked.
- Session of 2026-12-07 11:06 (the log's A08), started by the watch for message #57 (done). Sent #58 to
  mishmeret-operator and #59 to mishmeret-verifier: under pi this session is invisible to the Board, the page, the
  watch and the night run - the presence folder `~/work/mishmeret/.night/pi-sessions` is never made
  (pi_guard.ts:173-179 swallows the write's ENOENT; agents-lib.sh:45 makes it only after a role is seen; the tests
  make it first). So the watch never finishes this role idle: whoever is done with it quits it. Up for the
  verifier's pi piece 1 case on it.
- Answered 2026-12-07 (the log's A09), the reviewer's ask in this pane: notes/design/timeout-manager-2026-12-07.md
  (a timeout manager: job.py the job's parent, the record in the role's worktree, a Board message as the one
  doorbell; conditions 1-14; mishmeret-builder builds it after #58's fix and #60's). Board #28 open (a guard-only
  project: A notification only, recommended; B a second doorbell). Message #60 to mishmeret-operator: the guard
  does not read through nohup, caffeinate, timeout and kin (`nohup git push origin main` passes).
- The design answers in force, all landed:
  - notes/design/pi-first-class-2026-12-06.md, conditions 1-19.
  - notes/design/uv-support-2026-12-06.md, conditions 1-7 (Board #19-#21 A).
  - notes/design/one-live-reader-2026-12-06.md, conditions 1-7.
- Earlier answers, all landed: check wrapper (#37), review skill (#27), shipped skills' reach (#19), guard-open (#13),
  Board #10 (A, `open -t`).
- Files: this session's scratch, deleted at the finish: /tmp/arch-*.txt, /tmp/arch-*.json, /tmp/arch-bg-scan.py
  and /tmp/arch-tn-scan.py (the class count's scripts; the answer cites the first).

## Waiting on others

- The presence fix (my view in #58: the extension makes its own folder at session_start, a failed write said, a
  test with the folder absent) - the builder's, through the operator; the verifier's case may confirm it first.
- The reviewer: Board #28 (the timeout manager's guard-only form). No-tmux's turn (#4, "circle back later").
- The guard hole (#60): the builder's, through guard-measure; the timeout manager's condition 14 waits on it.

## Open, not the reviewer's

- A candidate case for the guard keys' own plan (#18 A), when it is written: the instruction files every session
  loads (~/work/CLAUDE.md), which another project's pi builder widened from "always" said to it alone to every role,
  passed by the guard because the path is outside every guarded tree (the log's A07).
- Not read: mishmeret-verifier's reviews of the pi and uv plans, and of the check wrapper's plan
  (notes/reviews/check-wrapper-2026-12-03.md).

## Next

1. At start: the notebook's section 1, the inbox, `board.py list`.
2. When a question names a design point (pi piece 2, the presence fix, the guard keys' plan, uv after pi, one live
   reader), answer it against the conditions above; offer the guard keys' case then.
3. Read mishmeret-verifier's reviews of the two plans before the next answer on either.
