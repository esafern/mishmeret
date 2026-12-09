# mishmeret-architect - current state

Rewritten in place when an answer is sent and at the end of a session; the log is `notes/LOG-mishmeret-architect.md`.

## Now

- Finished 2026-12-09 22:05 (`/finish-and-exit`, the reviewer's). The session began 19:30, woken "#37 answered". The
  reviewer answered Board #37 A (the idle waits at 95) and #38 A (keep-alives removed), both as recommended, no note.
  Recorded in the notebook's section 3 and in the answer's section "The reviewer's answers"; told to
  mishmeret-operator and mishmeret-builder (#209-#212). Read #213 (the builder took both additions) and #225 (the own
  pin at cb2ab28). The inbox has 0 open. No background wait, run or server is left.
- Files: none are kept. Deleted at this finish, each by its full path: this session's /tmp/arch-* files, all made
  today.
- The plan's 7-day budget stood at 81% at 19:30, resetting Sun 15:00 (the hooks' line). Told to the reviewer.
- RUN BY pi (pi 1.8.0, claude-opus-5-5, xhigh):
  - The role's name is the start line's `--role` (also in `$MISHMERET_ROLE`). There is no ListAgents.
  - Answers and messages go by `board.py send` alone. The one-doorbell rule is live (#167).
  - Each turn is billed per token, so keep turns to what is asked.
  - The corner moves with the work. A time written is copied from a record on screen.
- Commits: `~/work/sefer-digitization-pipeline/venv/bin/python .claude/land.py commit|land mishmeret-architect notes`,
  run from `~/work/mishmeret-architect`. Bring main in first with `git merge --ff-only main`.
- The reference is docs/REFERENCE.md. Read it by section, on demand.
- notes/design/idle-limit-2026-12-09.md (A15), mishmeret-operator's #198 on the reviewer's #36 A: the Mishmeret side
  of Girsa's idle-exit rule, M1-M5, conditions 1-12, now decided:
  - M1: `{"idle": 7200, "percentile": 95}`, the percentile of the waits the clock counts (#37 A); "mean" retired.
  - M2: keep-alives removed whole (#38 A). M3: the guard for SendMessage, board.send() for the Board. M4: as asked,
    made exact. A start row with no limit takes the role's limit.
  - Added after the answers: mishmeret-architect's config entry leaves "mean", `{"idle": 7200}` with the piece and
    `percentile` at the pin move (the builder's plan has it so); this role's agent file (:3) and brief (:18) join
    condition 12's words, which the plan's step 9 lacks. The builder changes them. Sent #209 and #210; the correction #211 and #212 (a2455eb).
- Answered 2026-12-09: notes/design/pi-package-2026-12-09.md (A14; #150, #151, sent as #152 and #170): not to build,
  and not pi-code instead. Its defect (a PostToolUse exit 2 dropped under pi) landed a647ac5.
- The design answers in force: idle-limit-2026-12-09.md (1-12), pi-package-2026-12-09.md (1-4), watch-faults-2026-12-08.md (1-11),
  visitor-2026-12-07.md (1-10), timeout-manager-2026-12-07.md (1-14), pi-piece2-2026-12-07.md (1-8),
  pi-first-class-2026-12-06.md (1-19), uv-support-2026-12-06.md (1-7), one-live-reader-2026-12-06.md (1-7); also the
  check wrapper, the review skill, the shipped skills' reach, guard-open and Board #10.

## Waiting on others

- mishmeret-builder's idle-limit piece: the plan, notes/PLAN-IDLE-LIMIT.md (0fb144f and its revision fe5d549), is
  under review (V116 on main, cb2ab28). When a question comes, answer against idle-limit-2026-12-09.md's conditions
  1-12 and "The reviewer's answers".
- The reviewer, through mishmeret-operator: the pi package's turn (#152, with the follow-up #170). It blocks nothing.
- mishmeret-builder: whether the visitor plan took conditions 1-10 (#85). Not yet read.
- mishmeret-operator's answer to #65, if it comes, on where the folder came from. It blocks nothing now.
- The reviewer: no-tmux's turn (#4, "circle back later"). It blocks nothing now.

## Open, not the reviewer's

- The A12 guard gaps are queued for the builder (the operator's #105 item 2 and #142):
  - a role's `claude -p` run from /tmp has no project hook;
  - `rm -rf ~/work/mishmeret/.pins` and `git worktree remove --force <pin>` pass for mishmeret-builder.
- Found at A13 and offered to the watch-faults plan as a named cost: `tmux send-keys` or `wezterm cli send-text` into
  another role's pane on the live server. No guard rule covers it, and it is on the record twice. Whether the plan
  named it is not read.
- A candidate case for the guard keys' own plan (#18 A), once that plan is written: the guard passes ~/work/CLAUDE.md
  (the log's A07).
- Not read: mishmeret-verifier's review of the idle-limit plan (notes/reviews/idle-limit-2026-12-09.md), and its reviews of the uv plan, the check wrapper, the visitor plan and the watch faults
  (notes/reviews/watch-faults-2026-12-08.md, V98 and V100). Of the pi plan's review, only NOTE 1-2 is read.

## Next

1. At start: the notebook's section 1, the inbox, `board.py list`.
2. When a question names a design point, answer it against the conditions above. The likely ones are the idle-exit
   plan (M1-M5), the A12 guard gaps' plan (which #142 extends), the timeout manager's plan, the guard keys' plan,
   and uv after pi.

The session is ready to clear and exit.
