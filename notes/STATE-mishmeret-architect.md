# mishmeret-architect - current state

Rewritten in place when an answer is sent and at the end of a session; the log is `notes/LOG-mishmeret-architect.md`.

## Now

- Session started 2026-12-08 23:06 by the watch, for message #128. #128 is answered: notes/design/watch-faults-2026-12-08.md,
  landed 6117c02 and sent as message #129 (23:19); #128 is marked done. The inbox is empty and the corner is idle
  (A13).
- RUN BY pi (pi 1.8.0, claude-opus-5-5, xhigh):
  - Its name is the start line's `--role`; there is no ListAgents.
  - Answers and messages go by `board.py send`; there is no SendMessage.
  - Each turn is billed per token: keep turns to what is asked.
  - The corner moves with the work. A time written is copied from a record on screen.
- Commits: `~/work/sefer-digitization-pipeline/venv/bin/python .claude/land.py commit|land mishmeret-architect notes`,
  run from `~/work/mishmeret-architect`. Bring main in first with `git merge --ff-only main`.
- Answered 2026-12-08: notes/design/watch-faults-2026-12-08.md, mishmeret-builder's #128 on part M of
  notes/PLAN-WATCH-FAULTS.md (5e03ac0).
  - The case holds. Its counts are doubled: 706 calls, not 1,443.
  - Q1: the pointer `URGENT: message #N`, where N is this role's open message to the same receiver, by name, and N's
    own text begins "URGENT:".
  - Q2: `<state_dir>/rings.txt` modified within 180 s, written only when the ring step succeeds; not the plist.
  - Q3: a SendMessage passes only to an exact role name of a `projects` project; every other address is judged as this
    project's. This pass is a scaffold, taken down once each project's pin rings every message. Girsa's watch is on;
    its pin has no ring.
  - Conditions 1-11.
- The design answers in force: visitor-2026-12-07.md (1-10), timeout-manager-2026-12-07.md (1-14),
  pi-piece2-2026-12-07.md (1-8), pi-first-class-2026-12-06.md (1-19), uv-support-2026-12-06.md (1-7),
  one-live-reader-2026-12-06.md (1-7); also the check wrapper, the review skill, the shipped skills' reach, guard-open
  and Board #10.
- Files: /tmp/arch-inbox.txt, /tmp/arch-status.txt, /tmp/arch-plan.md, /tmp/arch-msgs.txt, /tmp/arch-types.txt and
  /tmp/arch-wf/. These hold this session's measures; the results are in the answer and the log's A13. Delete them at
  the finish.

## Waiting on others

- mishmeret-builder: whether the watch-faults plan takes conditions 1-11, or asks again. Whether the visitor plan
  took conditions 1-10 (#85) is not yet read.
- mishmeret-operator's answer to #65, if it comes: only where the folder came from; it blocks nothing now.
- The reviewer: no-tmux's turn (#4, "circle back later"). It blocks nothing now.

## Open, not the reviewer's

- Found at A12, and since queued by the operator in #105 (item 2) for the builder, after #102: a role's `claude -p`
  from /tmp runs with no project hook, and `rm -rf ~/work/mishmeret/.pins` or `git worktree remove --force <pin>`
  passes for mishmeret-builder.
- Found at A13, offered to the plan as a named cost: `tmux send-keys` or `wezterm cli send-text` into another role's
  pane on the live server. There is no guard rule; it is on the record twice.
- A candidate case for the guard keys' own plan (#18 A), once that plan is written: ~/work/CLAUDE.md is passed by the
  guard (the log's A07).
- Not read: mishmeret-verifier's reviews of the uv plan, the check wrapper, the visitor plan and the watch faults
  (#127); of the pi plan's review, only NOTE 1-2.

## Next

1. At start: the notebook's section 1, the inbox, `board.py list`; a reply from mishmeret-builder on the watch faults
   first.
2. When a question names a design point (the watch-faults revision, the A12 guard gaps' plan, the timeout manager's
   plan, the guard keys' plan, uv after pi), answer it against the conditions above.
