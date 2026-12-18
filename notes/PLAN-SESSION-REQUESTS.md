## The case

The second-sessions request (#953, #955, #957, from girsa-operator through mishmeret-operator; #980 and #988, #994,
findings on it). The reviewer's order: #960 ("yes", 2026-12-16: plan first, after the two guard holes), then Board
#95 A (after rule reach 1a, 7, 2 and 1b; 1b landed ..d4233f7, 2026-12-19). The first piece,
notes/PLAN-SECOND-SESSIONS.md (landed ..5347394), gave a second session an address (its transcript's `agent-name`,
ROLE-N); these are what it left. Each claim read on main at b9ef5ab:

1. A WAITER IS NOT TOLD OF A SECOND SESSION'S FINISH (#953). Girsa, 12-16: girsa-builder-4 told girsa-verifier-4
   a plan was next, finished at 06:57, and girsa-verifier-4 waited until 10:27; the reviewer found it. A second
   session owns no corner (docs/REFERENCE.md, A SECOND SESSION), so it cannot say whom it waits for, and `quiet`
   and the page's stall line, which read `waiting_for` from corners, cannot see the wait. `board.py wait` waits on
   an item's answer alone.
2. SESSION ROWS DO NOT NAME THE SESSION (#955). `session_event` (mishmeret/board.py:676) writes `role` and
   `session` (the id); a second session's start row is under its role, with nothing saying which session it was.
   The operator learned of girsa-builder-4's start from the reviewer, nine minutes on.
3. NO SCRIPT TELLS AN OPERATOR OF STARTS AND STOPS (#957; the reviewer in girsa-operator's pane, relayed: "for mish
   - also ask for a script for each proj operator so they are told starts and stops"). Girsa runs a stopgap over
   `claude agents --json --all` each minute, its prefix written in it, a start and stop inside a minute missed, no
   pi session seen.
4. A SECOND SESSION'S FINISH TAKES THE ROLE'S CORNER (#980). `board.py finished` (board.py:1777-1780) posts under
   `args.role` with `session_of_role(role)` (:624), the running session NAMED the role - the role's own, not the
   second session that finished. `landed`'s docstring (:584) says the corner shows Finished "until a session other
   than `session` runs as that role": with the role's own session recorded and running, the corner says Finished
   while it works.
5. NOT THIS PIECE'S: a message never rung (#988, #994: a session `claude agents` called busy, idle after a
   compaction). Its cause - an idle compaction's summary read as a turn by `role_usage.turn_ended` - was fixed by
   the missed ring's piece (notes/PLAN-MISSED-RING.md; 19f2d5d, c60f174, 12-16), after 5f8c0e4, the pin Girsa ran
   when it missed, and in 15a2e06, the pin it runs now. Nothing to build; the plan names it so no one asks again.

THE MEASURE (to come, on both records, read-only): the second sessions' starts and finishes on each project's
Board and transcripts (a session's name from its transcript's `agent-name`); the landed rows a second session posted
under its role (#980's count); the waits on a second session by message text (#953's).

## Files

To be named with the design.
