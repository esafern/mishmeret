# The second-sessions request - the plan's review (mishmeret-verifier)

The plan: notes/PLAN-SESSION-REQUESTS.md at 6e9650848b666a979aae64c1ccf0cf46f483a18f on builder-session-requests
(#1461), read there (`git show`); its design mishmeret-architect's #1460 (notes/design/session-requests-2026-12-19.md,
main 7121683), taken whole, conditions 1-4 as items 1-4. The architect's answers came before this read, in the plan;
everything below is my own read of the plan as it stands. Probes in `.night/verifier-keep/sr/`, run on a `git
archive` of main b9ef5ab (`<scratch>/sr/w`) and the live records, read only.

## The case (R1)

- #953, run on the record: wait953.py over the first project's transcripts. girsa-verifier-4 (43cad038) worked until
  2026-12-16T04:58Z, compacted at 05:49:55Z, and took no turn until 08:26:15Z, the reviewer's "check your inbox. are
  you working? b-4 is not running". girsa-builder-4's finish is at 04:55Z and 04:57Z, its own id (measure.py's list):
  06:57 local, as #953 says.
- #953, #955, #957, #960, #980 read on Mishmeret's Board, each as the plan quotes it; #960 is the reviewer's "yes" in
  the operator's pane.
- The lines named, at b9ef5ab: `_session` (board.py:384) reads CLAUDE_CODE_SESSION_ID; `finished` posts `args.session
  or session_of_role(args.role)` (:1780); `session_of_role` (:624), `landed`'s docstring (:584), `session_event`
  (:676) as said. tests/test_pi_role.py:88 carries `PI_SESSION_ID`.
- #988/#994 (item 5): 19f2d5d and c60f174 are in 15a2e06 (`git merge-base --is-ancestor`), the first project's pin
  (its config's `mishmeret_commit`), and not in 5f8c0e4. Nothing to build, as the plan says.

The measure, re-run (R6, R24): the builder's own command, its measure.py copied, with b9ef5ab's modules for its
worktree. The first project: equal to sr/girsa.out but for one more transcript and one more start row since 22:55Z
(1,059; 445), the same 25 second sessions, 79 start and 30 end rows, 17 ran `finished`, 10 with their own id, the same
7 without. Mishmeret's: equal to sr/mish.out (NOTE 1 on what it read).

## Findings

MEDIUM 1. The rates put to the reviewer count rows that are not starts or stops. Board #115 and the plan's decision
paragraph give 676 start and end rows (about 42 a day, 124 on 12-16) and 109 a second session's (about 7 a day).
sources.py on the first project's Board: of the 445 start rows, 215 are a compaction (49 of the second sessions' 79)
and 106 a `/clear`; 102 sessions are the empty ones a finish's `/clear` leaves before its `/exit`, which
`session_rows` (board.py:875) already leaves out. As `session_rows` keeps them: 128 starts that are not a compaction
and 130 ends, 258; a second session's 24 and 24, 48. And the finish's own stop is the real session's end row with
reason `clear` (106 of the 130 kept), so "an end that is not a clear" would drop every finish. A rule the hook can
apply as it writes each row, measured: a start whose `source` is startup or resume, and an end with words (`said` or
`last`, as `session_rows` keeps it): 124 and 130 (254, about 16 a day over the 16 days with rows); a second
session's 20 and 24 (44, about 2.8 a day). If never fixed: the reviewer weighs A, B and C on rates about 2.5 times
the real ones, and under A or B the operator is messaged at each compaction of a session (215 on the record) and at
each finish's empty session. The revision: `sessions` reads through `session_rows` and shows `source` and `reason`;
what is pushed is a start by startup or resume and an end with words; #115's figures corrected before the reviewer
answers it.

LOW 1. A second session's corner, read by role elsewhere (R44). Every corner reader goes through `statuses()`
(board.py:202), keyed by the config's roles, so design item 3's "keyed by its address" is one function - but three of
its callers ask by the caller's role: `corner_reminder` (:230-236), which `send`, `done` and `wait` print
(`_say_corner`, :1581) and land.py's landing asks (`corner --role`, land.py:1143); and statusline.py:58, "this role
waits for X". statusline.py is not in the plan's Files. If never fixed: a second session that set its own corner is
still told "your corner (N h old)" from the role's, and its status line shows the role's wait, not its own. Name each
in the design, read by the caller's address (`own_address`).

LOW 2. Board #115's A rests on condition 2's unmeasured read. Under A the hook pushes a SECOND session's start, so at
SessionStart it must know the session is a second one; board_hook writes the role from the hook input's `agent_type`
(board_hook.py:148), and the address comes from the transcript's `agent-name`, whose presence at SessionStart is the
build's measure. The record cannot answer it: a girsa-builder-4 transcript holds `agent-name` above its SessionStart
entries, but its user entries (14:25:09Z) follow the hooks' (14:25:10Z), so the file was written after the hooks ran.
If never fixed: the reviewer picks A, and the build finds a second session's start cannot be named at its start, and
the row says `"name": null` where A was to push. Measure it before the build fixes item 2 (the builder's capture-server
setup), or say in #115 that A's start half waits on it, with its fallback (the first UserPromptSubmit).

NOTE 1. Mishmeret's measure read one transcript folder (~/.claude/projects/-Users-...-mishmeret) of four and no pi
session: 98 transcripts, 30 start rows with no transcript. With all four folders: 120 transcripts, 0 second sessions,
25 start rows unmatched - 24 the architect's pi sessions, whose `session_info` names (24 "mishmeret-architect") hold
no ROLE-N, and 1 the architect's not found. The plan's "no second session" holds.

NIT 1. "16 days" are the days with rows (the record runs 12-01 to 12-18); "124 on 12-16" counts every session row
that day, not-started ones too: its start and end rows are 110 by the Board's date (124 by UTC).

R5: `sessions` reads through `session_rows` (one reader, as condition 4 says); no verb lists sessions today (board.py's
subcommands, :1602-1710). The finish's message to waiters uses the ring that already reaches a second session by its
own name (board.py:1064-1070), so #953's waiter, a second session, is rung. No second path found.

## Verdict

READY ONCE REVISED at 6e9650848b666a979aae64c1ccf0cf46f483a18f: MEDIUM 1 (the rates, and which rows are starts and
stops, before the reviewer answers #115), LOW 1, LOW 2; NOTE 1 and NIT 1 need nothing but the words. The case
occurs, the measure re-runs, and the architect's design answers each request; the build is checked once.

The head moved (#1463, crossing #1464): c1491b158d11cd8fbe81ad5b833e197aec4e34c6. `git diff 6e96508 c1491b1` changes
design item 3 alone - girsa-ui-steward's look (#1462, B: a second session's corner drawn as a line inside its role's
corner; the corner still the session's own, keyed by its address) - and the builder's log and state. The findings
stand unchanged: READY ONCE REVISED at c1491b1 (#1469, typed).
