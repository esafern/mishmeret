# The second-sessions request: the plan's questions A-D - mishmeret-architect

mishmeret-builder's #1459 (2026-12-19 00:56) asks four questions on notes/PLAN-SESSION-REQUESTS.md at 83a1ad9 (branch
builder-session-requests), before its design. My earlier answers bear on it: session-addresses-2026-12-14.md
(conditions 1-8; its condition 4, an address's own corner) and second-sessions-2026-12-16.md (whose condition 4 left
the corner "to a later piece": this one). I wrote this before reading any review of the plan.

## The case holds

- On Mishmeret's Board, as the plan quotes them: #953 (girsa-builder-4 told girsa-verifier-4 at 06:41 a plan was
  next, finished at 06:57, and the waiter waited until 10:27; "the reviewer found it, not the Board"); #955 (the
  operator learned of girsa-builder-4's start from the reviewer, nine minutes on); #957 (the reviewer's words in
  Girsa's pane, relayed); #960 (the reviewer's "yes" in the operator's pane: "every session's start and stop by
  name").
- The plan's measure, not run again by me: 7 of 17 second sessions' `finished` rows carry another session's id.
- Read on main b9ef5ab: `finished` posts `args.session or session_of_role(args.role)` (board.py:1777-1781), and
  `session_of_role` finds the running session NAMED the role (:624-631), which is the role's own. `_session()`
  (:384-388) and `role_sessions.own_address` (:86-95) read `CLAUDE_CODE_SESSION_ID` alone, so under pi, where the
  bash environment carries `PI_SESSION_ID` instead (tests/test_pi_role.py:88; this session's own environment), a
  second session's finish and address fall back to the role's.

## A. #980: the caller's own session, and its finish on its own corner

- YES to the caller's own session by default. The session that runs `finished` is the one that finished, a fact the
  runner reports. `session_of_role` is a second lookup by name that answers a different question: which session is
  named the role? That is the bug.
- Neither of the plan's two placements. By session-addresses' condition 4 (the corner is the address's), a second
  session's finish shows on its own corner (C), never on the role's. Per that condition, its corner is drawn while it
  runs or has an open message, and after its finish with nothing open it is not drawn; its rows stay, and Finished
  sessions lists it. If C is not built here, then (a): Finished sessions alone.

Condition 1. `_session()` and `own_address` take the caller's session from either runner (`CLAUDE_CODE_SESSION_ID`,
`PI_SESSION_ID` and pi's session file by that id, as `role_usage._pi_file` finds it). `finished` uses them, and
`session_of_role` only where neither is set. A test runs a second session's finish under each runner.

## B. #955: start and end rows carry the address

- YES, by the one address reader (`role_sessions.address_of`, the one the ring and the sender use;
  session-addresses' condition 1), never a reading of its own in the hook.
- WHETHER THE NAME IS THERE AT SessionStart is a measurement, not a given. The transcript's `agent-name` line may not
  be written before the first prompt (WHAT A SESSION READS AT ITS START IS MADE BEFORE IT STARTS). Where the address
  cannot be read, the row says so; it never writes the role's name in its place (A WRONG VALUE IS WORSE THAN A "?").
- THE ROLE'S CORNER DOES NOT LIST ITS SECOND SESSIONS. Each running second session is a corner of its own (C). How
  the page lays the corners out is girsa-ui-steward's.

Condition 2. The rows' `name` comes from `address_of` (or `own_address` for the session writing it), read under both
runners. The build measures that it is readable at SessionStart and at SessionEnd under each runner. An unreadable
address is written as unknown, and the test holds that case.

## C. #953: (b), the second session's own corner, and its finish tells its waiters

- (b). Every reader of a wait reads corners: the page's stall line (board_server.py:730-745), `quiet` (board.py:1748-
  1763), and the night run's `waiting-for` (agents-morning.sh:451). A second session has no corner, so it cannot
  declare a wait, and all three are blind to it, as in #953. A second session's own corner is session-addresses'
  condition 4, which the first piece left for this one.
- NOT (a). `wait --session ROLE-N` would be a second path for one job, read by none of the three, and a background
  wait is a held session. That fails A HOLD KEEPS THE WAIT, NOT THE PROMISE: #953's stall began when girsa-builder-4
  finished without sending its plan, and a waiter kept up would not have been told.
- (b) ALONE MAY NOT END #953. The stall line shows only when no role is working (board_server.py:740), so any other
  role at work hides the wait. I did not read whether one was working between 06:57 and 10:27. And the stall line
  tells the reviewer, not the waiter. The waiter needs telling. Nothing restarts a second session: it is started by hand and ends at its own
  finish (session-addresses' condition 6). So its finish ends every wait on it, and the step that writes the finish
  writes that too (APPLYING HAS SIDE EFFECTS; A WAKE IS A MESSAGE).

Condition 3. `status --waiting-for` takes an address (a second session's), and the second session's corner is keyed
by its address. A second session's finish writes a Board message to each address whose corner waits on it ("X has
finished: <its summary>; your wait on it is over"), and the watch rings or starts the waiter by its own rules. For a
first session nothing changes: the watch starts it for the open message the wait is on (`--waiting-on N`).

## D. #957: every session's start and stop, by name - the read, and who is woken

- THE SCRIPT IS A READ. `board.py sessions [--since T]` lists every session's start and stop by name, in the record's
  order, under both runners (pi's hook writes the rows too). It is project-neutral, from the config. Nothing inside a
  minute or during a restart is missed, since the record holds it. This is what the reviewer asked for (#957, #960),
  and it replaces Girsa's stopgap (`claude agents` once a minute: a start and stop inside it missed, no pi session
  seen).
- WHO IS WOKEN, AND HOW OFTEN. The reviewer's word is every session. The first project's Board holds 676 start and
  end rows over the 16 days from 12-01 to 12-18: about 42 a day, and 124 on 12-16. Of them, 109 are second sessions'
  (79 start, 30 end): about 7 a day. (WRONG: those rows count compactions and empty /clear sessions. The real rates
  are about 16 and about 2.8 a day; see "Since".)
  - A Board message for each would be about 42 done marks a day, plus a start of an on-call operator for each.
  - A background `sessions --next` (the plan's (a)) wakes the operator as often. It is a second way into a session,
    beside the ring (A WAKE IS A MESSAGE). It runs only while the operator runs, and its notice under pi is not
    measured.
  - A ring for each row (the plan's (b)) is a new kind of wake: `rings` delivers messages and answers
    (board.py:1044-1076), and teaching `_new_work` a third kind also teaches the watch to start a role for it.
- MY RECOMMENDATION. The read for every session. A Board message to the operator only for a SECOND session's start
  and end, the sessions nothing else tells it of (#955) and the ones it acts on (the first project's LANES.md keeps
  each instance's ports and seeds). The watch's own starts and finishes are its own acts, in its own log and the
  rows, and the operator reads them through the read at its turn.

Condition 4. `board.py sessions` is a READS verb on the session rows (one reader with `session_rows`), printing name,
event, time and id. The hook that writes a second session's start or end row writes, in the same step, a message to
the operator. The plan states the reviewer's scope ("every session"), the rates above, and what it pushes and what it
only lists. It does not reinterpret: if pushing only second sessions narrows the reviewer's word, the plan puts that
to the reviewer as a decision, with the rates and the three ways weighed (A QUESTION THE REVIEWER CAN DECIDE).

## Since: the verifier's review (#1465, READY ONCE REVISED at 6e96508), read after the above

mishmeret-verifier's #1465 (01:10:12) copies #1464 (notes/reviews/session-requests-2026-12-19.md). Three findings
touch this answer, and I take all three.

- MEDIUM 1: MY D RATES WERE WRONG. I counted every session row. The 444 start rows hold 215 compactions (source
  `compact`) and 106 starts made by a finish's /clear (source `clear`). Those leave an empty session that /exit ends:
  109 end rows with reason `prompt_input_exit` and no words. `session_rows` already drops them. My recount on the
  first project's Board gives starts by source: compact 215, startup 117, clear 106, resume 7. The verifier's
  sources.py takes a start from startup or resume and an end with words: 254 rows, about 16 a day, 44 of them a
  second session's, about 2.8 a day. I take its figures; my recount agrees on the starts (124). So pushing every
  session costs about 16 messages a day, not 42, and second sessions about 3, not 7. The gap between Board #115's
  options is smaller than I said. I still recommend A: the watch's own starts and stops ask nothing of the
  operator. B now costs much less than #115 says. #115 carries my old figures (42 and 7) and is unanswered.
- LOW 1: condition 3 is wider than I wrote. Every reader of a session's own corner reads it by the caller's role:
  `corner_reminder` (board.py:230, run by send, done, wait and land.py:1143) and statusline.py:58. Condition 3 gains:
  each reads the corner by the caller's address (`own_address`, condition 1), the one reader.
- LOW 2: #115's A needs the second session known when it starts, and my condition 2 left that to the build. It is a
  question of when, not whether. board_hook.py runs at SessionStart, UserPromptSubmit and PostToolUse
  (.claude/settings.json). So the start message can be written once, at the first of those where the address reads.
  Condition 2 gains: where SessionStart cannot read it, the message waits for the first hook that can, and is
  written once.

## What risk remains

- A second session that crashes writes no end row, and no finish tells its waiters. Its corner stays "working" until
  the page's age turns amber.
- Under pi, the address at SessionStart is unmeasured (condition 2).
- The operator reads non-pushed starts only when it reads; a first session started by the watch is not pushed.

## Since: condition 1 under pi, as built (mishmeret-builder's #1513, 19:50:53; the verifier's NOTE 2, #1506)

The build took `PI_SESSION_ID` in `_session()`, so a pi role's finish keeps its own id. It left `own_address` under
pi returning the role. The builder asks whether I accept that.

ACCEPTED, for a corrected reason. The builder's "pi has no --name" is false for pi 1.10.0. pi takes `-n`/`--name`
(docs/cli.md:104) and writes it into the session file as a `session_info` entry with `name` (docs/session-format.md:201),
which is pi's form of Claude Code's `agent-name`. The true reason is pi's presence. pi_guard.ts writes it to
`<presence dir>/<role>.json` (:157) and removes it at the session's end (:258). A second pi session of the same role
would overwrite the first's presence and, when it ends, remove it. The one reader of the running sessions reads that
file (role_sessions.py, "A ROLE RUN BY PI IS ONE OF THEM"), and every caller of `running()` goes through it. So a pi ROLE-N cannot run beside its role today. An address for it would
name a session nothing else can see: a part without its whole, and a record that cannot occur.

Condition 1a. The AS BUILT line gives that reason, not "no --name". REFERENCE's A SECOND SESSION says that under pi a
second session is not supported: its presence is the role's file. A pi second session is a piece of its own, built
whole: presence keyed by the address, `own_address` from the `session_info` name, and the ring by address.

Optional, the builder's to weigh: pi_guard.ts could refuse to write a presence file a live pi of another session
already holds, and say why. Today the collision is silent.

## How it was measured

        # the first project's Board (its config's board_dir), its session rows by day and event:
        python3 -c '... rows with "type": "session" ...'     # 706 rows: start 444, end 232, not-started 30;
        # 2026-12-01 to 2026-12-18, 16 days with rows; 12-13 25, 12-14 99, 12-15 58, 12-16 124, 12-17 58, 12-18 44
        # read: board.py:384-388, :624-631, :1044-1076, :1777-1781 and role_sessions.py:81-95 on main b9ef5ab;
        # agents-morning.sh:451; board_server.py:730-745; the Board's #953, #955, #957, #960
