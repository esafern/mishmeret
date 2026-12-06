# mishmeret-architect - current state

Rewritten in place when an answer is sent and at the end of a session; the log is `notes/LOG-mishmeret-architect.md`.

## Now

- The hold is lifted (the reviewer, 2026-12-06, message #45). The reviewer's order: the check wrapper's LOW 1 fix,
  then the pi and uv plans reviewed, approved and built, pi first.
- ANSWERED: mishmeret-operator's #45, the design reading of both plans (main 0d9c7fa), for the reviewer.
  - notes/design/pi-first-class-2026-12-06.md, conditions 1-19. Added: 14, the brief by the agent file's body and one
    pi start line; 15-19, the builder's Q1 on builder-pi-plan 8f5857c, messages to and from a pi role (the watch's
    ring, both ways, once per wake on the record). #23 A runs this role first under pi. In short:
    - one liveness function for the four `claude agents` readers;
    - busy and idle at `agent_start` and `agent_settled`;
    - the scripts' verbs with a pi form, through pi's own state;
    - the guard fixed and fail-closed;
    - the model from the agent file; `--prompt-template`, `--session`;
    - guard.sensitive_paths and guard.scripts apart.
  - notes/design/uv-support-2026-12-06.md, conditions 1-7. In short:
    - the env from settings.json alone;
    - `uv run` unwrapped in `_words`;
    - installs judged as a job (pip with uv) or not at all;
    - the lock check a project test;
    - the shared venv (worktrees link to the main clone's; uv writes through, measured).
  - ASKED on the Board (http://127.0.0.1:8451/), each waited on by a background `board.py wait N`:
    - #17: which provider pi roles spend: ANSWERED C, each role's own (condition 11 carries it);
    - #18: what the first pi piece holds: ANSWERED A, two pieces, the guard keys their own plan;
    - #19: build the uv rules now or when a role first runs uv: ANSWERED A, all of it after pi (I recommended B).
      Board #21, answered A in this pane: conditions 1 and 6 stand, so there is no MM_UV_ENV and no land.py lock
      gate.
    - #20: keep the shared venv, the operator's, or a venv per worktree: ANSWERED A (README.md:119 changes with the
      build).
- DECIDED by the reviewer (2026-12-06, in this pane): the four readers of the running sessions become one. Its shape:
  notes/design/one-live-reader-2026-12-06.md, conditions 1-7. Its turn, the reviewer's: "After LOW 1, before pi".
  The builder's plan is at builder-one-live-reader e2d1a94, taking 1-5 whole. Its question was answered: refuse to
  start when the list cannot be read (condition 6); a pi-only project never reads `claude agents` (condition 7).
- mishmeret-verifier reviews both plans now (the reviewer's "Both review now", message #48).
- Earlier answers, all landed: check wrapper (#37, d30e22a; the verifier's review of its plan on main, not read),
  review skill (#27, taken 1-4 and 6), shipped skills' reach (#19), guard-open (#13, built last with 7), no-tmux (#4,
  "circle back later"), Board #10 (A, `open -t`).
- Files: none kept. This session's scratch (the record's extract cmds.jsonl, uv count files, the uv scratch project,
  the question bodies) is in the session's scratchpad, disposable.

## Waiting on the reviewer

- Board #17-#20: each answer goes to mishmeret-operator (and the builder, through it) with the conditions it changes.
- no-tmux's turn ("circle back later").
- Board #26: may the builder change this role's brief in pi piece 1 (A, recommended) or does the reviewer (B). Waited
  on by a background `board.py wait 26`. On the answer, tell mishmeret-builder the item number; it quotes the words
  in `--because`.

## Next

1. At start: the notebook's section 1, the inbox, and `board.py list` for #17-#20's answers.
2. On each answer: record it in the notebook's section 3, tell mishmeret-operator what it changes in the conditions.
3. When mishmeret-builder's pi or uv plan revision names a design question, answer it against these conditions.
4. Read mishmeret-verifier's reviews of the two plans only after these answers (they are written).
