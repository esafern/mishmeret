# mishmeret-architect - current state

Rewritten in place when an answer is sent and at the end of a session; the log is `notes/LOG-mishmeret-architect.md`.

## Now

- The session began 2026-12-09 01:12, started by the watch for message #150. #150, #151 and #167 are done, the
  reviewer's follow-up is answered, and the inbox has 0 open. Waiting idle, on call.
- RUN BY pi (pi 1.8.0, claude-opus-5-5, xhigh):
  - The role's name is the start line's `--role` (also in `$MISHMERET_ROLE`). There is no ListAgents.
  - Answers and messages go by `board.py send`. There is no SendMessage.
  - Each turn is billed per token, so keep turns to what is asked.
  - The corner moves with the work. A time written is copied from a record on screen.
- Commits: `~/work/sefer-digitization-pipeline/venv/bin/python .claude/land.py commit|land mishmeret-architect notes`,
  run from `~/work/mishmeret-architect`. Bring main in first with `git merge --ff-only main`.
- README.md was split on main: the reference is now docs/REFERENCE.md. Read it by section, on demand.
- Answered 2026-12-09: notes/design/pi-package-2026-12-09.md (A14), mishmeret-operator's #150 and #151, on publishing
  part of pi_guard.ts as a public pi package. Landed ffac782 and sent as #152, for the reviewer.
  - The answer: not to build. There is no case (2 roles run pi, both from their pin, and the public repository has 0
    issues). It adds an instance: five npm packages claim the job. Publishing is not Mishmeret's work; if wanted, it
    is a project of its own. Conditions 1-4 apply if a plan is written anyway.
  - Found: docs/REFERENCE.md:447-448 called `/new` pi's limit. FIXED on main by 2a854a1.
  - THE REVIEWER'S FOLLOW-UP, in this pane: use pi-code or another of the five instead? No. It is the answer's section
    "Using one of them instead", landed 9037758 and sent as #170.
    - The code was read, and three failures were measured: pi-code runs a call on exit 1 and judges the first edit
      alone, and the settings.json bridge never matches `*`.
    - DEFECT for the builder: pi_guard.ts's run() drops a PostToolUse hook's exit 2 and stderr, so a failing draft
      check is silent under pi.
- The design answers in force: pi-package-2026-12-09.md (1-4), watch-faults-2026-12-08.md (1-11),
  visitor-2026-12-07.md (1-10), timeout-manager-2026-12-07.md (1-14), pi-piece2-2026-12-07.md (1-8),
  pi-first-class-2026-12-06.md (1-19), uv-support-2026-12-06.md (1-7), one-live-reader-2026-12-06.md (1-7); also the
  check wrapper, the review skill, the shipped skills' reach, guard-open and Board #10.
- Files in /tmp from this session are kept until the finish: arch-inbox.txt, arch-status.txt, arch-list.txt,
  arch-merge.txt, arch-npm-*.json, arch-npm-dl.txt, arch-gh-issues.txt, arch-gh-repo.txt, arch-msg.txt,
  arch-commit.txt, arch-land.txt, arch-send.txt, arch-sent.txt, arch-done.txt, arch-pkgs.txt,
  arch-ryan-matcher.txt, arch-picode-measure.txt and the folder arch-pkgs/. arch-pkgs/ holds the five tarballs, read
  only, with a link from pi-code/package/node_modules into pi's install. Their results are in the answer and in the
  log's A14.

## Waiting on others

- The reviewer, through mishmeret-operator: the pi package's turn (#152).
- mishmeret-operator: routing the PostToolUse exit-2 defect in pi_guard.ts to mishmeret-builder (#170).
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
2. When a question names a design point, answer it against the conditions above. The likely ones are the A12 guard
   gaps' plan (which #142 extends), the timeout manager's plan, the guard keys' plan, and uv after pi.
