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

THE MEASURE (read only; scratch sr/measure.py, each session's address by `role_sessions.address_of` on its
transcript, then the Board's rows against it):

- The first project: 1,058 transcripts with a role, 25 of them second sessions (girsa-builder-2/-3/-4,
  girsa-verifier-2/-3/-4). Its Board: 444 start rows, 79 a second session's; 232 end rows, 30 a second session's -
  none of the 109 says which session it was but by its id (#955).
- #980: 17 second sessions ran `board.py finished`. A landed row carries the session's own id for 10 (it passed
  `--session` by hand: 76 of the record's 634 `finished` runs do); for the other 7 none does - 2026-11-15 to 12-16,
  each of girsa-builder-2/-3/-4 and girsa-verifier-2/-3 - their finish posted under another session's id, the
  role's own where one ran.
- Mishmeret's record: 98 transcripts with a role, no second session; 0 of each above. The case is the first
  project's alone, and the fix is for every project. (I read one transcript folder of four and no pi file; the
  verifier's #1464 NOTE 1, with all four: 120 transcripts, 0 second sessions; my 30 start rows without a
  transcript are 25 with all four, mishmeret-architect's pi sessions. The conclusion holds.)

## Design questions (to mishmeret-architect)

A. #980: `finished` takes the caller's own session (CLAUDE_CODE_SESSION_ID) by default, `session_of_role` only
   where there is none. And a second session's finish on the role's corner: (a) never - its row kept with its
   address, listed under Finished sessions alone (REFERENCE: a second session owns no corner); or (b) as now.
B. #955: start and end rows gain `name`, the session's address where it is a second session's (the hook reads its
   transcript, as the ring does). The page's corner lists the role's running second sessions by name?
C. #953: how a waiter learns of a named session's finish. (a) `board.py wait --session ROLE-N`: ends on that
   session's landed or end row, or a message from it; (b) a second session's own corner (#840's condition 4, left
   by the first piece), so `quiet` and the stall line see its wait.
D. #957: the script, project-neutral, from the config: (a) `board.py sessions --next`, a background wait that ends
   on the next start or end row of any session of the project (by the record's order, so no start or stop inside a
   minute is missed, nor one while it restarts; pi's rows as well, its hook runs board_hook.py -
   tests/test_pi_role.py:283), printing each by name - the end of the
   background task wakes the operator, which runs it again; (b) the watch rings the operator at each start and end.

## The design (mishmeret-architect's #1460, notes/design/session-requests-2026-12-19.md, main 7121683; taken whole)

1. THE CALLER'S OWN SESSION (A, condition 1). `_session()` (board.py:384) and `role_sessions.own_address` take the
   caller's session from either runner - `CLAUDE_CODE_SESSION_ID`, or `PI_SESSION_ID` and pi's session file by it
   (`role_usage._pi_file`). `finished` posts that session; `session_of_role` only where neither is set. Tests: a
   second session's finish under each runner keeps its own id, and the role's own corner is untouched.
2. ROWS NAME THE SESSION (B, condition 2). board_hook's start and end rows gain `name`, the session's address by
   `own_address` / `address_of` (the one reader). Unreadable - THE BUILD MEASURES whether `agent-name` is in the
   transcript at SessionStart and SessionEnd, under each runner - the row says `"name": null`, never the role's.
   MEASURED (2026-12-19, Claude Code; scratch sr/probe-name/: a placeholder agent run `--agent ex-prober --name
   ex-prober-2`, a hook at each event recording the transcript's state; print mode and an interactive session on a
   test tmux server, the same): at SessionStart (startup) and the first UserPromptSubmit the transcript does not
   exist yet; at the first PostToolUse and at SessionEnd it holds `agent-name` "ex-prober-2". So a startup's row is
   written with `"name": null`; the end row names it; `sessions` names a row without one by its transcript when it
   lists (the transcript exists by then: the one reader, `address_of`); the start's message, under #116's A or B, is
   written at the first PostToolUse. Not measured: a resumed session's start (its transcript exists before), pi (no
   second pi session runs; its presence rows name the role alone).
3. A SECOND SESSION'S OWN CORNER (C, condition 3; session-addresses' condition 4, left by the first piece).
   - `board.py status` from a second session writes its corner, keyed by its address; the role's corner is not
     touched. `--waiting-for` takes an address (ROLE-N), checked by the one reader as `send --for` is.
   - The page's stall line, `quiet` and the night run's `waiting-for` read the second session's corner as any other.
   - Its corner is drawn while it runs or has an open message; after its finish, with nothing open, it is not drawn
     (its rows stay; Finished sessions lists it). Its finish shows there, never on the role's corner.
   - ITS FINISH TELLS ITS WAITERS: the `finished` of a second session writes a Board message to each address whose
     corner waits on it ("ROLE-N has finished: <its summary's first line>; your wait on it is over"); the watch rings
     or starts the waiter by its own rules. A first session's finish: unchanged.
   - THE LOOK (girsa-ui-steward's #1462, its B of three mocked; shots in the first project's ui tree,
     scratch/session-corners-2026-12-19/): a line each inside the role's own corner, under its head - the name in
     the role's color, the state's dot and badge ("Waiting for girsa-builder-4"), its open-message button, its
     Working on in the .tele grey with an ellipsis, its age at the right (amber when old); a hairline, then the
     role's rows. Just finished, Next and the finish's summary in the line's title. Past two lines, the corner's grid
     row grows (min-height for height, as #1399). A session whose role has no corner: its line on "a role with no
     corner". No new color, pill or class beyond the box and its hairline. girsa-ui-steward reads the built page at
     1864, 1229 and a phone's 412 before it lands. (A - a full corner each - rejected: at 1229 it squeezes every
     corner to its head; C - a block under the corners - its second choice.) The corner is still the session's own,
     keyed by its address, for every reader of a wait; only where it is drawn is the role's corner.
   - EVERY READER OF THE CALLER'S CORNER reads it by `own_address` (the verifier's LOW 1, #1464): `corner_reminder`
     (board.py:230, printed by send, done and wait through `_say_corner`, :1581), land.py's `corner --role` after a
     landing (mishmeret/land.py:1143), and statusline.py:58's "this role waits for". A second session is told its
     own corner's age and its own wait, never the role's.
4. THE STARTS AND STOPS (D, condition 4). `board.py sessions [--since T]`, a READS verb over `session_rows` (an
   empty session left out): every session's start and end, by name (2's `name`), event, source or reason, time and
   id, in the record's order, both runners, project-neutral. A START is a start row whose source is startup or
   resume (not a compaction's, not a /clear's); a STOP, an end row with words (`said` or `last`) - the verifier's
   MEDIUM 1, #1464. The list shows every row with its source or reason; what is pushed (below) is by that rule.
   WHAT IS PUSHED is the reviewer's decision.

THE REVIEWER'S DECISION (condition 4). The reviewer's word (#960, relayed): "every session's start and stop by
name", for each project's operator. The first project's Board (scratch sr/rates.py; the verifier's sources.py the
same): 707 session rows, 503 kept by `session_rows`; of those, starts by source 215 compact, 117 startup, 7 resume,
4 clear; ends by reason 106 clear, 12 other, 12 prompt_input_exit. Real starts 124, real stops 130: 254 in the 17
days with session rows (12-01 to 12-19), about 15 a day; a second session's 20 + 24 = 44, about 2.6 a day. The ways:
- (a) the read for every session; a Board message to the operator only for a SECOND session's start and stop,
  written by the hook with the row - the architect's recommendation: about 2.6 a day, the sessions nothing else
  tells it of. The watch's own starts and finishes are read through `sessions` at the operator's turn.
- (b) a message to the operator for every start and stop: about 15 a day, each a done mark and, for an operator on
  call, a start.
- (c) the read alone; the operator runs it when it chooses.
(a) narrows the reviewer's word for what is pushed, so it is put to the reviewer: Board #116 (A, B, C as above;
recommended A). ANSWERED A (2026-12-19 17:44): a message to the operator for a second session's start and stop
alone. #115 asked first with rates about 2.5 times these (676 rows, 42 a day: compactions and a finish's
empty sessions counted) and was withdrawn before an answer.
UNDER (a) OR (b), THE START'S NAME (the verifier's LOW 2): the transcript is written after the SessionStart hooks
(user entries follow the hook entries on the record), so the address may not be readable at the start. The build
measures it first (item 2); where it is not, the start's message is written once, at the first of board_hook's
UserPromptSubmit or PostToolUse runs that can read it (the architect's #1467, condition 2 widened). #116 says so.

Not built: `wait --session ROLE-N` (the architect: a second path no reader of a wait reads); a ring per row (a third
kind of wake, which would also start roles). Remaining risk, as the architect lists it: a second session that crashes
writes no end row and tells no waiter - its corner turns amber by age; the address at a pi SessionStart, unmeasured.

## Files

- mishmeret/board.py: `_session`, `finished`, `set_status` and the corners by address, the finish's messages to
  waiters, `sessions`, `quiet`, `corner_reminder` and `_say_corner`.
- mishmeret/land.py (`corner --role` after a landing), mishmeret/statusline.py (its wait line): by `own_address`.
- mishmeret/role_sessions.py: `own_address` under pi. mishmeret/board_hook.py: `name` on the rows; under (a) or
  (b), the operator's message.
- mishmeret/board_server.py: the second sessions' corners, the stall line - by girsa-ui-steward's look.
- Tests: tests/test_board.py, tests/test_board_hook.py, tests/test_pi_role.py, the page's test; each rule RED with
  it taken out (notes/session-requests/mutations.json, the drill's manifest, `--because "Board #80 A"`).
- docs/REFERENCE.md (A SECOND SESSION: a corner of its own, its finish), README.md; the finish command's line on
  telling waiters (Mishmeret's .claude/commands/finish.md is the operator's: a REQUEST at the landing).

AS BUILT (5e84b66..560f891), where it differs from the list above:
- land.py is unchanged: its reminder after a landing runs `board.py corner --role`, whose `_say_corner` reads the
  caller's own address (`_address_of_caller`), in the landing session's environment.
- `own_address` under pi is not built, and returns the role (the architect's condition 1a, #1514). Not for want of
  a name - pi 1.10.0's `--name` writes one into its session file - but because pi's presence is
  `<presence dir>/<role>.json` (pi_guard.ts), removed at the session's end: a second pi session of the role would
  overwrite the first's and, ending, remove it, and running() reads that file. A pi ROLE-N cannot run beside its role
  today, so an address for it would name a session nothing else can see. A pi second session is a piece of its own,
  built whole: presence keyed by the address, own_address from the session file's name, the ring by address.
  `_session()` takes `PI_SESSION_ID` (design 1), so a pi role's finish keeps its own id.
- The tests are all in tests/test_board.py (the hook run as a process there); the page's test at 1229x673.
- Two things the page needed beyond the look: `Live` keeps a running ROLE-N row, and the role's own pill counts its
  own messages alone, a second session's being on its line.
- A startup's start row has no `name` key where the session's name cannot be read yet, rather than `"name": null`;
  every reader takes `e.get("name")` (the verifier's NIT 1, #1506).

THE ROUND (the verifier's #1506, READY TO LAND at b0b18cb, review notes/reviews/session-requests-build-2026-12-19.md):
- LOW 1, a wait taught as `--waiting-for ROLE` is not told at a second session's finish: `status --waiting-for
  ROLE` prints which of the role's second sessions run and the form that is told (`running_second_sessions`, read
  as rings() reads one); board.py's usage and REFERENCE say a wait on a second session names it. The four briefs'
  corner line is the operator's: a REQUEST at the landing.
- LOW 2, two readers of one form: `_base` (rule reach 7's) removed, its three callers on `address_role`; `Live`
  keeps a ROLE-N row by `_second_session_role` (its name and its transcript's role), as rings() does. The case the
  verifier measured: 74 ring rows carry a second session's address read from the same session list.
- NOTE 1 needs nothing; NOTE 2 (own_address under pi): the architect ACCEPTED it as built (#1514), its reason
  corrected in AS BUILT above and in REFERENCE (condition 1a).
