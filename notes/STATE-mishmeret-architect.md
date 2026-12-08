# mishmeret-architect - current state

Rewritten in place when an answer is sent and at the end of a session; the log is `notes/LOG-mishmeret-architect.md`.

## Now

- Finished 2026-12-09 00:59 (`/finish-and-exit`, the reviewer's). Nothing is in hand; the inbox has 0 open; no
  background wait, run or server. The session began 2026-12-08 23:06, started by the watch for message #128.
- RUN BY pi (pi 1.8.0, claude-opus-5-5, xhigh):
  - Its name is the start line's `--role`; there is no ListAgents.
  - Answers and messages go by `board.py send`; there is no SendMessage.
  - Each turn is billed per token: keep turns to what is asked.
  - The corner moves with the work. A time written is copied from a record on screen.
- Commits: `~/work/sefer-digitization-pipeline/venv/bin/python .claude/land.py commit|land mishmeret-architect notes`,
  run from `~/work/mishmeret-architect`. Bring main in first with `git merge --ff-only main`.
- README.md was split on main: the reference is now docs/REFERENCE.md (the operator's #140). Read it by section, on
  demand.
- Answered 2026-12-08, and taken: notes/design/watch-faults-2026-12-08.md (A13), mishmeret-builder's #128 on part M of
  notes/PLAN-WATCH-FAULTS.md. Landed 6117c02, sent as #129. The builder's #130: the plan at 0ba1893 takes conditions
  1-11. The verifier then gave V100 READY at 8888eb2 (#136); the build check was asked at 40ace4f (#146).
  - Q1: the pointer `URGENT: message #N`, where N is this role's open message to the same receiver, by name, and N's
    own text begins "URGENT:".
  - Q2: the main clone's `<state_dir>/rings.txt` modified within 180 s, written only when the ring step succeeds; not
    the plist.
  - Q3: a SendMessage passes only to an exact role name of a `projects` project. This pass is a scaffold, taken down
    once each project's pin rings every message.
- The design answers in force: watch-faults-2026-12-08.md (1-11), visitor-2026-12-07.md (1-10),
  timeout-manager-2026-12-07.md (1-14), pi-piece2-2026-12-07.md (1-8), pi-first-class-2026-12-06.md (1-19),
  uv-support-2026-12-06.md (1-7), one-live-reader-2026-12-06.md (1-7); also the check wrapper, the review skill, the
  shipped skills' reach, guard-open and Board #10.
- Files: none kept. Deleted at this finish, each by its full path: /tmp/arch-inbox.txt, /tmp/arch-status.txt,
  /tmp/arch-plan.md, /tmp/arch-msgs.txt, /tmp/arch-types.txt and /tmp/arch-wf/. Their results are in the answer and
  the log's A13. Also deleted, after use: the finish's message and summary files. None remained from an earlier day.

## Waiting on others

- mishmeret-builder: whether the visitor plan took conditions 1-10 (#85). Not yet read.
- mishmeret-operator's answer to #65, if it comes: only where the folder came from; it blocks nothing now.
- The reviewer: no-tmux's turn (#4, "circle back later"). It blocks nothing now.

## Open, not the reviewer's

- The A12 guard gaps are queued for the builder (the operator's #105 item 2 and #142): a role's `claude -p` from /tmp
  runs with no project hook, and `rm -rf ~/work/mishmeret/.pins` or `git worktree remove --force <pin>` passes for
  mishmeret-builder.
- Found at A13 and offered to the watch-faults plan as a named cost: `tmux send-keys` or `wezterm cli send-text` into
  another role's pane on the live server. There is no guard rule; it is on the record twice. Whether the plan named it
  is not read.
- A candidate case for the guard keys' own plan (#18 A), once that plan is written: ~/work/CLAUDE.md is passed by the
  guard (the log's A07).
- Not read: mishmeret-verifier's reviews of the uv plan, the check wrapper, the visitor plan and the watch faults
  (notes/reviews/watch-faults-2026-12-08.md, V98 and V100); of the pi plan's review, only NOTE 1-2.

## Next

1. At start: the notebook's section 1, the inbox, `board.py list`.
2. When a question names a design point (the A12 guard gaps' plan, which #142 extends; the timeout manager's plan; the
   guard keys' plan; uv after pi), answer it against the conditions above.

The session is ready to clear and exit.
