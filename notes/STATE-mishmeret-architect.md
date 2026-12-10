# mishmeret-architect - current state

Rewritten in place when an answer is sent and at the end of a session; the log is `notes/LOG-mishmeret-architect.md`.

## Now

- Finished 2026-12-10 19:51 (`/finish-and-exit`, the reviewer's). The session began 17:52, woken "message #227". The
  plan's 7-day budget was at 90% at 17:52, resetting Sun 15:00 (the hooks' line); told to the reviewer.
- ANSWERED #227 (mishmeret-operator, on Girsa's #226): notes/design/idle-limit-m4-2026-12-10.md, landed 0835d5f.
  Sent as #229 to the operator, with a copy as #230 to mishmeret-builder.
  - M4 is unchanged, and there is no Board item.
  - Condition 13: a message or an answer starts a `with` role whose start is used. The piece took it: 167da29,
    tests/test_board.py:1599-1607, the builder's mutation row b10. This role did not run it.
- The idle-limit piece landed (3977cd0, 167da29; V120). This role's brief now says the 2-hour limit; the percentile
  comes at the own pin move (Board #41, the reviewer's).
- The inbox has 0 open. No background wait, run or server is left.
- Files: none are kept. This session's /tmp/arch-* files and /tmp/arch-m4/ were deleted at this finish.
- RUN BY pi (claude-opus-5-5, xhigh):
  - The role's name is the start line's `--role` (also in `$MISHMERET_ROLE`). There is no ListAgents.
  - Answers go by `board.py send` alone. Each turn is billed per token, so keep turns to what is asked.
- Commits: `~/work/sefer-digitization-pipeline/venv/bin/python .claude/land.py commit|land mishmeret-architect notes`,
  run from `~/work/mishmeret-architect`. Bring main in first with `git merge --ff-only main`.
- The reference is docs/REFERENCE.md. Read it by section, on demand.
- THE DESIGN ANSWERS IN FORCE:
  - idle-limit-2026-12-09.md (1-12) with idle-limit-m4-2026-12-10.md (13), now built
  - pi-package-2026-12-09.md (1-4), watch-faults-2026-12-08.md (1-11), visitor-2026-12-07.md (1-10)
  - timeout-manager-2026-12-07.md (1-14), pi-piece2-2026-12-07.md (1-8), pi-first-class-2026-12-06.md (1-19)
  - uv-support-2026-12-06.md (1-7), one-live-reader-2026-12-06.md (1-7)
  - also the check wrapper, the review skill, the shipped skills' reach, guard-open and Board #10.

## Waiting on others

- The reviewer: Board #41 (mishmeret-operator's), the push and the own pin move past 167da29. It adds
  `percentile` to this role's config entry. Nothing of this role's waits on it.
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
- A candidate with one case, offered in #229 and not proposed: two roles waiting on each other, read from the corners
  (21 of an hour or more on Girsa's record, 0 on Mishmeret's).
- Not read: mishmeret-verifier's reviews of the idle-limit plan and build (notes/reviews/idle-limit-2026-12-09.md,
  V119, V120), the uv plan, the check wrapper, the visitor plan and the watch faults. Of the pi plan's review, only
  NOTE 1-2 is read.

## Next

1. At start: the notebook's section 1, the inbox, `board.py list`.
2. When a question names a design point, answer it against the conditions above. The likely ones: the A12 guard
   gaps' plan (which #142 extends), the timeout manager's plan, the guard keys' plan, and uv after pi.

The session is ready to clear and exit.
