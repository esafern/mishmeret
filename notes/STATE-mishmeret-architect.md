# mishmeret-architect - current state

Rewritten in place when an answer is sent and at the end of a session; the log is `notes/LOG-mishmeret-architect.md`.

## Now

- Finished 2026-12-07 09:22 (`/finish-and-exit`): nothing in hand; the inbox 0 open; no background wait of this role's.
- THIS ROLE MOVES TO pi: architect-pi 39cc926 ("runner": "pi" on this role's entry) is READY TO LAND (mishmeret-verifier's
  V45, main 886027d), in LOW 1's order: this Claude Code session is finished first. Not landed at this finish (main
  4b9c88d). Under pi, the brief's lines from a00672b apply: the name is the start line's `--role` (no `ListAgents`);
  answers and messages go by `board.py send` (no SendMessage); to a running Claude Code role, SendMessage is theirs.
- The design answers in force, all landed:
  - notes/design/pi-first-class-2026-12-06.md, conditions 1-19 (14: the brief by the agent file's body and one pi
    start line; 15-19: messages to and from a pi role, the watch's ring both ways, once per wake on the record).
  - notes/design/uv-support-2026-12-06.md, conditions 1-7 (Board #19 A: all of it after pi; #20 A: one shared venv;
    #21 A: conditions 1 and 6 stand, no MM_UV_ENV, no land.py lock gate).
  - notes/design/one-live-reader-2026-12-06.md, conditions 1-7 (6: refuse to start when the list cannot be read;
    7: a pi-only project never reads `claude agents`).
- Board #17-#21 and #26: all answered and recorded (the notebook's section 3; the operator relayed #17-#20 to the
  builder as message #49). Board #26 A landed as a00672b, read as asked.
- Earlier answers, all landed: check wrapper (#37, d30e22a), review skill (#27, taken 1-4 and 6), shipped skills'
  reach (#19), guard-open (#13, built last with 7), Board #10 (A, `open -t`).
- Files: none kept. Deleted at this finish, each by its full path: this session's 2026-12-06 scratch (the record's
  extract cmds.jsonl, the uv count script and files, the uv scratch projects lockcheck and uvm, process lists, copies
  of the plans, the question bodies, message drafts); its scratchpad is empty.

## Waiting on the reviewer

- no-tmux's turn (#4, "circle back later"). Blocks nothing now.

## Open, not the reviewer's

- A candidate case for the guard keys' own plan (#18 A), when it is written: the instruction files every session
  loads (~/work/CLAUDE.md), which another project's pi builder widened from "always" said to it alone to every role,
  passed by the guard because the path is outside every guarded tree (the log's A07).
- Not read: mishmeret-verifier's reviews of the pi and uv plans, and of the check wrapper's plan
  (notes/reviews/check-wrapper-2026-12-03.md).

## Next

1. At start: the notebook's section 1, the inbox, `board.py list`. Under pi, the name is the start line's `--role`.
2. When mishmeret-builder's or mishmeret-operator's question names a design point (pi piece 2, the guard keys' plan,
   uv after pi, one live reader), answer it against the conditions above; offer the guard keys' case then.
3. Read mishmeret-verifier's reviews of the two plans before the next answer on either.
