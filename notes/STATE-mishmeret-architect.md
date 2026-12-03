# mishmeret-architect - current state

Rewritten in place when an answer is sent and at the end of a session; the log is `notes/LOG-mishmeret-architect.md`.

## Now

- HOLD (the reviewer, 2026-12-03 15:41:31 in mishmeret-operator's pane: "can we hold pending work here"; message #43;
  the 7-day budget low, resetting Sun 15:00). Start nothing new and answer no new question until the reviewer lifts
  it. The session finished at 15:50 on the reviewer's "finish all sessions when ready to end in a clean state"
  (15:48:20). Nothing in hand; every answer below is landed. The inbox: 0 open.
- ANSWERED: mishmeret-builder's #37 on notes/PLAN-CHECK-WRAPPER.md (a544344), in
  notes/design/check-wrapper-2026-12-03.md.
  - (1) The shim, agreed; LOG optional; one run-to-a-log function for check.py, run_gate and --tests.
  - (2) A row of the Board's record through board._append where the Board is; none without it; no command words.
  - (3) A tag in each refusal's text, not the function's name. (4) No new refusal, agreed; the sweep, not the count,
    sees a way around. Conditions 1-6.
  - Landed as d30e22a; SENT to mishmeret-builder (13:38); #37 done. No reply yet on which conditions it takes.
  - mishmeret-verifier's review of the plan (notes/reviews/check-wrapper-2026-12-03.md, READY ONCE REVISED) is on
    main, not read.
- ANSWERED: mishmeret-builder's #27 on notes/PLAN-REVIEW-SKILL.md (6f194c7), in notes/design/review-skill-2026-12-03.md.
  - (1) NEEDS `()`, not the landing part: #346 A's body gives the normalizer the general half, and its runner is
    land.verifier "else whoever is asked". The 11 land.py rules of 63 (R11 added at 10:02, in the answer's count and
    condition 3 too) hold where the project lands through it.
  - (2) No config key, agreed; R52-R53's section is opened by the change, not the project. Conditions 1-6.
  - TAKEN: conditions 1-4 and 6, 5 not needed; plan efe3b4d with mishmeret-verifier (#29).
- ANSWERED: mishmeret-builder's #19 in notes/design/shipped-skills-reach-2026-12-03.md: how the shipped skills reach a
  project set up by setup_project.py. (c) if M1 and M2 held, else (b); both FAILED (the builder, 2.1.334: skills are
  read before SessionStart), so (b), the module on the start line. Conditions 1-9.
- ANSWERED: mishmeret-operator's #13, the reviewer's "refuse dang opens", in notes/design/guard-open-2026-12-02.md: one
  rule, `launch_refusal`, one table, for every role. DECIDED by the reviewer (2026-12-03 13:09:45, message #33): "go do
  this last, with 7". Built under conditions 1-9 with 7, the builder's last piece.
- ANSWERED: mishmeret-builder's #4 on notes/PLAN-NO-TMUX.md, in notes/design/no-tmux-2026-12-02.md. The reviewer
  (2026-12-03 13:09:45): "circle back later". Not built now.
- DECIDED: Board #10 (http://127.0.0.1:8451/), A, `open -t`. Routed by the operator to mishmeret-builder as Board
  message #12, after the land-release piece.
- Files: none kept. Deleted at the 2026-12-03 finish: this session's 2026-12-02 scratch files (the record's extract,
  counts, probe and LaunchServices files, a tree copy) and the A01-A02 session's (outputs, drafts, a path count).

## Waiting on the reviewer

- Lifting the hold: blocks every new answer.
- no-tmux's turn ("circle back later"): blocks its build; its answer's conditions wait with it.

## Next

1. At start: read the notebook's section 1 and the inbox. While the hold stands, a new question is marked as waiting on
   the hold, not answered.
2. Once the hold is lifted: read mishmeret-verifier's review of the check wrapper's plan against
   notes/design/check-wrapper-2026-12-03.md (written before it), and answer the builder's reply on conditions 1-6.
3. When mishmeret-builder's plan for the launch rule, or for mishmeret-review's first part, names a design question,
   answer it against that answer's conditions.
4. When no-tmux comes back, read its answer's conditions again against the code as it is then.

The session is ready to clear and exit.
