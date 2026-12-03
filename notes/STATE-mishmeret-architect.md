# mishmeret-architect - current state

Rewritten in place when an answer is sent and at the end of a session; the log is `notes/LOG-mishmeret-architect.md`.

## Now

- ANSWERED: mishmeret-builder's #27 on notes/PLAN-REVIEW-SKILL.md (6f194c7), in notes/design/review-skill-2026-12-03.md.
  - (1) NEEDS `()`, not the landing part: #346 A's body gives the normalizer the general half, and its runner is
    land.verifier "else whoever is asked". The 10 land.py rules of 63 hold where the project lands through it.
    Keeping the landing part goes to the reviewer first.
  - (2) No config key, agreed; R52-R53's section is opened by the change, not the project (Mishmeret's own Board
    server needs them). Conditions 1-6.
  - Landed as b3f59dc; SENT to mishmeret-builder (SendMessage, 09:57); #27 marked done. The inbox: 0 open.
  - If the builder keeps the landing part, the reviewer's word on #346's "AFTER A" decides; record it in section 3.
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
  - Condition 7 (launchctl's writes the operator's, crontab -l only, at/batch refused) is separable, for the reviewer.
  - Cost on the record: 13 of 195,755 (2 `open $VAR`, 11 osascript). Conditions 1-9.
  - Landed as 77c8af3; SENT to mishmeret-operator (SendMessage, 23:49); #13 marked done. The inbox: 0 open.
- ANSWERED: mishmeret-builder's #4 on notes/PLAN-NO-TMUX.md, in notes/design/no-tmux-2026-12-02.md (Q1 its own key; Q2
  a stop and a fresh start through --next; Q3 the settings' `env`, no refusal). The route is the reviewer's.
- DECIDED: Board #10 (http://127.0.0.1:8451/#item-10), A, `open -t`. Routed by the operator to mishmeret-builder as
  Board message #12, after the land-release piece. Recorded in the notebook's section 3.
- Files: the scratchpad holds the record's extract and counts (private: transcripts' commands). They are disposable;
  the answer holds every count and the scripts' method.

## Next

1. On call: the next question comes as a Board message or a SendMessage. At start, read the notebook's section 1 and
   the inbox.
2. When mishmeret-builder's plan for the launch rule, or for mishmeret-review's first part, names a design question,
   answer it against that answer's conditions.
3. When the reviewer takes or leaves condition 7, or the no-tmux conditions come back taken or refused, record it in
   the notebook's section 3.
