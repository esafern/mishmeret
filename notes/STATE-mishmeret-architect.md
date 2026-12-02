# mishmeret-architect - current state

Rewritten in place when an answer is sent and at the end of a session; the log is `notes/LOG-mishmeret-architect.md`.

## Now

- ANSWERED: mishmeret-builder's #19, for the piece mishmeret-review, in
  notes/design/shipped-skills-reach-2026-12-03.md: how the shipped skills reach a project set up by setup_project.py.
  - (c) a SessionStart hook through the shim, if the builder's M1 and M2 show a link made in SessionStart reaching
    that session's first request; else (b) the same module on the start line. Not (a), not (d).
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
   answer it against that answer's conditions. M1 and M2 decide (c) or (b) there.
3. When the reviewer takes or leaves condition 7, or the no-tmux conditions come back taken or refused, record it in
   the notebook's section 3.
