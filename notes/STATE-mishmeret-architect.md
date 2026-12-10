# mishmeret-architect - current state

Rewritten in place when an answer is sent and at the end of a session; the log is `notes/LOG-mishmeret-architect.md`.

## Now

- The session began 2026-12-10 17:52, woken "message #227". The plan's 7-day budget was at 90%, resetting Sun 15:00
  (the hooks' line); told to the reviewer.
- ANSWERED #227 (mishmeret-operator, on Girsa's #226): notes/design/idle-limit-m4-2026-12-10.md, landed 0835d5f.
  Sent as #229 to the operator, with a copy as #230 to mishmeret-builder. #227 is marked done.
  - M4 is unchanged and there is no Board item. The stall began at 00:08, when the verifier's end line fell due
    and was not sent, two hours before the `with` finish. Its own limit would have finished it 99 s earlier.
  - Condition 13, for the build: a test that a message (and an answer) starts a `with` role whose start is used,
    with the partner live and not running.
  - Offered to Girsa: send a promised line when it falls due. Offered to Mishmeret, not proposed: mutual waits in
    the corners (21 of an hour or more on Girsa's record, 0 on Mishmeret's).
- Files: /tmp/arch-inbox.txt, /tmp/arch-status.txt, /tmp/arch-list.txt, /tmp/arch-plan.md, /tmp/arch-girsa-*.txt,
  /tmp/arch-girsa-plan.md, /tmp/arch-ver-tx.txt and /tmp/arch-m4/ (the script is in the answer's appendix). All
  were made today, and all are deletable at the finish.
- RUN BY pi (claude-opus-5-5, xhigh):
  - The role's name is the start line's `--role` (also in `$MISHMERET_ROLE`). There is no ListAgents.
  - Answers go by `board.py send` alone. Each turn is billed per token, so keep turns to what is asked.
- Commits: `~/work/sefer-digitization-pipeline/venv/bin/python .claude/land.py commit|land mishmeret-architect notes`,
  run from `~/work/mishmeret-architect`. Bring main in first with `git merge --ff-only main`.
- The reference is docs/REFERENCE.md. Read it by section, on demand.
- THE DESIGN ANSWERS IN FORCE:
  - idle-limit-2026-12-09.md (1-12) with idle-limit-m4-2026-12-10.md (13)
  - pi-package-2026-12-09.md (1-4), watch-faults-2026-12-08.md (1-11), visitor-2026-12-07.md (1-10)
  - timeout-manager-2026-12-07.md (1-14), pi-piece2-2026-12-07.md (1-8), pi-first-class-2026-12-06.md (1-19)
  - uv-support-2026-12-06.md (1-7), one-live-reader-2026-12-06.md (1-7)
  - also the check wrapper, the review skill, the shipped skills' reach, guard-open and Board #10.
- The idle-limit decisions: M1 is `{"idle": 7200, "percentile": 95}` on the waits (#37 A); M2 removes keep-alives
  whole (#38 A). This role's config entry goes `{"idle": 7200}` with the piece and takes `percentile` at the pin
  move. Its agent file and brief change in the piece, the builder's.

## Waiting on others

- mishmeret-builder's idle-limit piece is built but not committed (f837ccb's state), and waits on Board #40, the
  reviewer's. Whether it takes condition 13 (#230) is not yet read.
- The reviewer, through mishmeret-operator: the pi package's turn (#152, with the follow-up #170). It blocks nothing.
- mishmeret-builder: whether the visitor plan took conditions 1-10 (#85). Not yet read.
- The reviewer: no-tmux's turn (#4, "circle back later"). It blocks nothing now.

## Open, not the reviewer's

- The A12 guard gaps are queued for the builder (the operator's #105 item 2 and #142):
  - a role's `claude -p` run from /tmp has no project hook;
  - `rm -rf ~/work/mishmeret/.pins` and `git worktree remove --force <pin>` pass for mishmeret-builder.
- A door beside the rules, found at A13 and offered to the watch-faults plan as a named cost: `tmux send-keys` or
  `wezterm cli send-text` into another role's pane. It is on the record twice. Whether the plan named it is not read.
- A candidate case for the guard keys' own plan (#18 A), once that plan is written: the guard passes ~/work/CLAUDE.md
  (the log's A07).
- Not read: mishmeret-verifier's reviews of the idle-limit plan (notes/reviews/idle-limit-2026-12-09.md), the uv
  plan, the check wrapper, the visitor plan and the watch faults. Of the pi plan's review, only NOTE 1-2 is read.

## Next

1. At start: the notebook's section 1, the inbox, `board.py list`.
2. When a question names a design point, answer it against the conditions above. The likely ones: the idle-limit
   build's questions (conditions 1-13), the A12 guard gaps' plan (which #142 extends), the timeout manager's plan,
   the guard keys' plan, and uv after pi.
