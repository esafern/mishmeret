# mishmeret-architect - current state

Rewritten in place when an answer is sent and at the end of a session; the log is `notes/LOG-mishmeret-architect.md`.

## Now

- Finished 2026-12-09 04:22 (`/finish-and-exit`, the reviewer's). Nothing is in hand, and the inbox has 0 open. No
  background wait, run or server is left. The session began 2026-12-09 01:12, started by the watch for message #150.
- RUN BY pi (pi 1.8.0, claude-opus-5-5, xhigh):
  - The role's name is the start line's `--role` (also in `$MISHMERET_ROLE`). There is no ListAgents.
  - Answers and messages go by `board.py send` alone. The one-doorbell rule is live (#167).
  - Each turn is billed per token, so keep turns to what is asked.
  - The corner moves with the work. A time written is copied from a record on screen.
- Commits: `~/work/sefer-digitization-pipeline/venv/bin/python .claude/land.py commit|land mishmeret-architect notes`,
  run from `~/work/mishmeret-architect`. Bring main in first with `git merge --ff-only main`.
- The reference is docs/REFERENCE.md. Read it by section, on demand.
- Answered 2026-12-09: notes/design/pi-package-2026-12-09.md (A14), on publishing part of pi_guard.ts as a public pi
  package. It is mishmeret-operator's #150 and #151 (landed ffac782, sent as #152), and the reviewer's follow-up in
  this pane (landed 9037758, sent as #170).
  - The answer: not to build. There is no case, it adds an instance (five npm packages claim the job), and it is not
    Mishmeret's work. Conditions 1-4 apply if a plan is written anyway.
  - The follow-up: do not use pi-code or another package instead. Their code was read, and three failures were
    measured: pi-code runs a call on exit 1 and judges the first edit alone, and the settings.json bridge never matches
    `*`. None of them knows the role.
  - DEFECT for the builder (#170): pi_guard.ts's run() drops a PostToolUse hook's exit 2 and stderr, so a failing draft
    check is silent under pi. It bites no session today. Claude Code's side of this was not run here, so the fix's test
    should measure it.
  - The `/new` sentence in docs/REFERENCE.md is fixed on main (2a854a1).
- The design answers in force: pi-package-2026-12-09.md (1-4), watch-faults-2026-12-08.md (1-11),
  visitor-2026-12-07.md (1-10), timeout-manager-2026-12-07.md (1-14), pi-piece2-2026-12-07.md (1-8),
  pi-first-class-2026-12-06.md (1-19), uv-support-2026-12-06.md (1-7), one-live-reader-2026-12-06.md (1-7); also the
  check wrapper, the review skill, the shipped skills' reach, guard-open and Board #10.
- Files: none are kept. Deleted at this finish, each by its full path: this session's /tmp/arch-* files and the folder
  /tmp/arch-pkgs, which held the five tarballs and a link into pi's install. Their results are in the answer and in
  the log's A14, and the registry still serves the tarballs. None of the /tmp/arch-* files came from an earlier day.

## Waiting on others

- The reviewer, through mishmeret-operator: the pi package's turn (#152, with the follow-up #170). It blocks nothing.
- mishmeret-operator: routing the PostToolUse exit-2 defect to mishmeret-builder (#170).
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
- Not read: mishmeret-verifier's reviews of the uv plan, the check wrapper, the visitor plan and the watch faults
  (notes/reviews/watch-faults-2026-12-08.md, V98 and V100). Of the pi plan's review, only NOTE 1-2 is read.

## Next

1. At start: the notebook's section 1, the inbox, `board.py list`.
2. When a question names a design point, answer it against the conditions above. The likely ones are the PostToolUse
   exit-2 fix (#170), the A12 guard gaps' plan (which #142 extends), the timeout manager's plan, the guard keys' plan,
   and uv after pi.

The session is ready to clear and exit.
