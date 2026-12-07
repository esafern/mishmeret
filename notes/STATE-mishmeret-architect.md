# mishmeret-architect - current state

Rewritten in place when an answer is sent and at the end of a session; the log is `notes/LOG-mishmeret-architect.md`.

## Now

- Session started 2026-12-07 20:35 by the watch for message #84; on call, idle once #85 was sent (20:46).
- RUN BY pi (pi 1.8.0, claude-opus-5-5, xhigh). The name is the start line's `--role` (no ListAgents); answers and
  messages go by `board.py send` (no SendMessage). Each turn is billed per token: keep turns to what is asked. The
  corner moves with the work; a time written is copied from a record on screen.
- Commits: `~/work/sefer-digitization-pipeline/venv/bin/python .claude/land.py commit|land mishmeret-architect notes`
  from `~/work/mishmeret-architect` (bring main in with `git merge --ff-only main` first).
- Answered 2026-12-07, all landed:
  - notes/design/visitor-2026-12-07.md (A12; mishmeret-builder's #84 on notes/PLAN-VISITOR.md, 220132e): sent as
    #85, landed 4c461fe. The case holds. Q1 `.pins/` is the mark, with "no role signal" (input or environment) in
    place of "no agent_type" - a visitor's subagent carries its own; the visitor path the Claude Code hooks' alone,
    never the ref hook. Q2 step aside. Q3 mishmeret/demo.py, nothing written outside its folder, its project by
    setup_project.py, the guard shown through its hook. Q4 agreed. Conditions 1-10.
  - Earlier today: #77 (A11, the orphan usage files: not this role's); timeout-manager-2026-12-07.md (A09, 1-14,
    Board #28 DECIDED A); pi-piece2-2026-12-07.md (A10, 1-8, sent as #64).
- The design answers in force before today: pi-first-class-2026-12-06.md (1-19), uv-support-2026-12-06.md (1-7),
  one-live-reader-2026-12-06.md (1-7); check wrapper, review skill, shipped skills' reach, guard-open, Board #10.
- Files kept: /tmp/arch-visitor.d0Kx (the clone, the probes, the messages) until the session's finish; delete it then
  by its full path.

## Waiting on others

- mishmeret-builder: whether the visitor plan takes conditions 1-10, or asks again.
- mishmeret-operator's answer to #65 (12:48), if it comes: only where the folder came from; blocks nothing now.
- The reviewer: no-tmux's turn (#4, "circle back later"). Blocks nothing now.

## Open, not the reviewer's

- Found at A12, for the guard's own plan or the reviewer (not raised on the Board yet): the guard lets a role's
  `claude -p` through, and in a folder with no project settings (/tmp) it runs with no project hook; `rm -rf
  ~/work/mishmeret/.pins` and `git -C ~/work/mishmeret worktree remove --force <pin>` pass for mishmeret-builder.
- A candidate case for the guard keys' own plan (#18 A), when it is written: the instruction files every session
  loads (~/work/CLAUDE.md), passed by the guard because the path is outside every guarded tree (the log's A07).
- Not read: mishmeret-verifier's reviews of the uv plan, the check wrapper's plan and the visitor plan; of the pi
  plan's review, only NOTE 1-2.

## Next

1. At start: the notebook's section 1, the inbox, `board.py list`.
2. When a question names a design point (the visitor plan's revision, pi piece 2's, the timeout manager's plan, the
   guard keys' plan, uv after pi), answer it against the conditions above; offer the guard keys' case then.
