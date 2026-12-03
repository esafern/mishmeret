# mishmeret-architect - current state

Rewritten in place when an answer is sent and at the end of a session; the log is `notes/LOG-mishmeret-architect.md`.

## Now

- HOLD (the reviewer, 2026-12-03 15:41:31 in mishmeret-operator's pane: "can we hold pending work here"; message #43;
  the 7-day budget low, resetting Sun 15:00). Start nothing new and answer no new question until the reviewer lifts
  it. Nothing was in hand: every answer below is landed.
- ANSWERED: mishmeret-builder's #37 on notes/PLAN-CHECK-WRAPPER.md (a544344), in
  notes/design/check-wrapper-2026-12-03.md.
  - (1) The shim, agreed; LOG optional; one run-to-a-log function for check.py, run_gate and --tests.
  - (2) A row of the Board's record through board._append where the Board is; none without it; no command words.
  - (3) A tag in each refusal's text, not the function's name. (4) No new refusal, agreed; the sweep, not the count,
    sees a way around. Conditions 1-6.
  - Landed as d30e22a; SENT to mishmeret-builder (13:38); #37 done. The inbox: 0 open.
- ANSWERED: mishmeret-builder's #27 on notes/PLAN-REVIEW-SKILL.md (6f194c7), in notes/design/review-skill-2026-12-03.md.
  - (1) NEEDS `()`, not the landing part: #346 A's body gives the normalizer the general half, and its runner is
    land.verifier "else whoever is asked". The 11 land.py rules of 63 (10 as first sent; R11 was missed) hold where
    the project lands through it.
  - (2) No config key, agreed; R52-R53's section is opened by the change, not the project (Mishmeret's own Board
    server needs them). Conditions 1-6.
  - Landed as b3f59dc; SENT to mishmeret-builder (09:57); #27 done. TAKEN: conditions 1-4 and 6, 5 not needed; plan
    efe3b4d with mishmeret-verifier (#29). The inbox: 0 open.
- ANSWERED: mishmeret-builder's #19, for the piece mishmeret-review, in
  notes/design/shipped-skills-reach-2026-12-03.md: how the shipped skills reach a project set up by setup_project.py.
  - (c) a SessionStart hook if the builder's M1 and M2 held, else (b) the same module on the start line. Both FAILED
    (the builder, 00:03-00:04, 2.1.334: the session reads its skills before SessionStart), so (b). The builder's plan
    for it goes to mishmeret-verifier as a piece of its own, before mishmeret-review.
  - One module; agents.sh's link_skills goes or calls it. Links in `$CLAUDE_PROJECT_DIR/.claude/skills/` alone.
  - A skill is linked only where its config parts are: a guard-only project gets push-and-pin alone.
  - pi: `--skill` per skill from the pin. Conditions 1-9.
  - Landed as 8f5a02c; SENT to mishmeret-builder (SendMessage, 00:03); #19 marked done. The inbox: 0 open.
- ANSWERED: mishmeret-operator's #13, the reviewer's "refuse dang opens", in notes/design/guard-open-2026-12-02.md.
  - One rule, `launch_refusal`, with one table, read as `inplace_refusal` reads, for every role, the operator too.
  - `open` passes with -t/-e/-f/-R, with -a and a viewer (Preview, QuickTime Player, TextEdit), or plainly on a shown
    kind judged after the link. osascript, automator, shortcuts and xdg-open's kin are refused whole.
  - Cost on the record: 13 of 195,755 (2 `open $VAR`, 11 osascript). Conditions 1-9.
  - Landed as 77c8af3; SENT to mishmeret-operator (SendMessage, 23:49); #13 marked done.
  - DECIDED by the reviewer (2026-12-03 13:09:45, message #33): "go do this last, with 7". Built under conditions 1-9
    with 7 (launchctl's writes the operator's, crontab -l alone, at/batch refused), the builder's last piece.
- ANSWERED: mishmeret-builder's #4 on notes/PLAN-NO-TMUX.md, in notes/design/no-tmux-2026-12-02.md (Q1 its own key; Q2
  a stop and a fresh start through --next; Q3 the settings' `env`, no refusal). The reviewer (2026-12-03 13:09:45):
  "circle back later". Not built now.
- DECIDED: Board #10 (http://127.0.0.1:8451/#item-10), A, `open -t`. Routed by the operator to mishmeret-builder as
  Board message #12, after the land-release piece. Recorded in the notebook's section 3.
- Files: the scratchpad holds the record's extract and counts (private: transcripts' commands). They are disposable;
  the answer holds every count and the scripts' method.

## Next

1. While the hold stands: a new question is marked as waiting on the hold, not answered. Once the reviewer lifts it,
   on call as before: the next question comes as a Board message or a SendMessage; at start, read the notebook's
   section 1 and the inbox.
2. When mishmeret-builder's plan for the launch rule, or for mishmeret-review's first part, names a design question,
   answer it against that answer's conditions.
3. When no-tmux comes back ("circle back later"), read its answer's conditions again against the code as it is then.
