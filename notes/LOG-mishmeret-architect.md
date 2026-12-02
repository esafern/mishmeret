# Mishmeret's architect - the log

Questions, answers and open work, each the moment it is known; a time from `date`. One item per question, newest
first (`A01.`, `A02.` ...); what git records is not repeated here. Each message sent is recorded here.

A01. **[2026-12-02, roles in Claude Code's background sessions (notes/PLAN-NO-TMUX.md)]**
    * **[09:03]** The role's first session. mishmeret-builder's DESIGN QUESTIONS, Board message #4 (sent 09:02:58):
      Q1-Q3 on the plan at 2aa21b8, branch builder-no-tmux. This worktree fast-forwarded to main 1ce1693.
    * THE CASE holds on the record: the reviewer's two prompts and "go" are in the builder's transcript. The plan's
      times are UTC (local 15:29 and 15:40), a NIT.
    * MEASURED, read only:
      - The shared tmux server's global environment holds MISHMERET_AS, MISHMERET_CONFIG (the first project's) and
        MISHMERET_CONFIG_BY_SHIM.
      - `ps -E` reads a same-user process's environment on macOS.
      - `MISHMERET_TERMINAL=`, `MISHMERET_BOARD_PORT=` and `MISHMERET_NIGHT_GAP=` each make `config.py --shell` exit 1.
      - Between 09:03 and 09:11, a daemon spawned from mishmeret-verifier's worktree held a placeholder
        MISHMERET_CONFIG; it had exited by 09:14.
    * **[09:14]** THE ANSWER written, notes/design/no-tmux-2026-12-02.md: Q1 its own key; Q2 yes, through --next;
      Q3 the settings' `env` from one list, no refusal. Landed on main fe14aed; mishmeret-verifier's review
      (cc67863) landed just before it, and I have not read it.
    * **[09:15]** SENT to mishmeret-builder by SendMessage: the answer's path and its conditions, 1.1-3.4. Board #4
      marked done.
