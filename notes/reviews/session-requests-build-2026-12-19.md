# The second-sessions request's build (#953, #955, #957, #980; #1501)

Branch builder-session-requests, head b0b18cb6c5a71b0b4d63e7600ef23f5c18feb677 (`git rev-parse` in the copy), on main
71e1791. Plan notes/PLAN-SESSION-REQUESTS.md with its AS BUILT; my plan review
notes/reviews/session-requests-2026-12-19.md (V344, READY ONCE REVISED at c1491b1; revised at 1a45da6). Every run
is in `<scratch>/sq/`: `b` and `frozen`, clones at b0b18cb; the probes kept in `.night/verifier-keep/sr/build/`.

**Verdict: READY TO LAND** at b0b18cb. LOW 1-2, NOTE 1-2 and NIT 1 do not block it.

**The round (#1509), READY TO LAND at 07cf3e4a9d4fa5c01b74dfa2b406ae2e6e361c2d** - its section at the end.

## Checks run

- The gate, frozen form (`land.py gate --tree <scratch>/sq/b`): 456 passed, the builder's count.
- The drill, the 50 rows alone (`--only notes/session-requests/mutations.json`): baselines passed (3 selections, red
  0), then RED 50, GREEN 0, faults 0. Each red read by its first `E` line (`drill/said.txt`): the new tests'
  assertions, KeyErrors on the new fields, DID NOT RAISE on the new refusals; s13 (`status` refuses, "nothing to
  report": the address gone from the row), s23 (no waiter told), s42 (the test reads a stall of None), s43 (no
  cornerless line), s46 (no pill keyed by the address to click: a 30 s timeout) - each on its row's decision.
- THE CASE (#953), on the first project's real transcripts and config, a scratch Board. In process (`case953.py`):
  `own_address` gives girsa-verifier-4 for 43cad038 and girsa-builder-4 for 5b359cc2; the waiter's corner is its own
  (the role's untouched); the finish tells girsa-verifier-4 by a message for it; the role's last finish stays None.
  Through the hook and the CLI (`case953cli.sh`): SessionStart with no transcript yet (as measured) - no name, nothing
  told; the first PostToolUse tells the operator "girsa-builder-4 started (startup)", a second adds nothing; the
  finish tells the waiter; SessionEnd's row names girsa-builder-4 and tells the operator "stopped (other)"; `sessions`
  names the start by its transcript; the role's own inbox lists the waiter's message as another session's; the status
  line reads -4's wait for session name girsa-verifier-4, none for girsa-verifier. NOT RUN through the CLI: `status`
  and `finished` as those two sessions - the guard refuses a command setting MISHMERET_ROLE ([role-variable]; R29).
  They ran as the functions `main()` calls, with the address it passes; its environment read is
  test_a_finish_records_the_session_that_ran_it_under_either_runner (s1-s3 RED).
- My plan review's MEDIUM 1 (the rates), on the real record: `board.py sessions` over the first project's Board, rc 0,
  476 lines, none named "?". A second session's starts: startup 14 + resume 6 = 20; its ends: clear 12 +
  prompt_input_exit 6 + other 6 = 24 - the plan's 20 + 24. The hook pushes REAL_STARTS (startup, resume) and an end
  with words.
- LOW 1 (readers by the caller's address): `_say_corner` reads `_address_of_caller`; land.py runs `board.py corner` in
  the landing session's environment (land.py:1143); statusline.py:58 reads `corners()` by session name. Probe
  `r5probe.py`: the role's reminder shows its own corner, -4's its own, -7's (none set) "not set".
- LOW 2 (the name at a start): measured by the builder; the build tells a startup's start at the first PostToolUse
  that reads it, or with its stop (the case above).
- The builder's "look hardest" 1, `claude agents --json` naming a second session ROLE-N, is on the record: 74 ring
  rows on the first project's Board carry address girsa-verifier-4, session 43cad038 (`rown.py`); a ring's address
  is `rings()`' `lv["name"]`, from `live_agents()`, the list `Live._read` reads. My own listing in this check (12
  rows) held no second session. 2: NOTE 2. 3: the manifest holds both entries whole, 55, no file twice.
- The page: girsa-ui-steward's #1496 asked one change (`.chead.sub`'s nowrap) and "land it"; b0b18cb is that line
  alone in the product, with a test of each child's right edge at 412. R52: `second_sessions` on the first project's
  record, 31,656 events: 14 ms with two second sessions live; a request writes nothing (`r52.py`).
- The night run: `waiting-for` reads the role's own corner; a wait on ROLE-N keeps it while `role_info`, by name,
  finds that session running.

## Findings

LOW 1. A wait is told at a second session's finish only when it names the session, and what the roles read teaches
the role. `tell_waiters` (board.py:664) tells a corner whose `waiting_for` is the finishing address. Mishmeret's four
briefs' corner line (BRIEF-mishmeret-*.md:15-16; the first project's not read) and board.py's usage (:18) say
`--waiting-for ROLE`, and the `--waiting-on` help (:1718) "the message #N to the role waited for"; REFERENCE's new
text says it "may name a second session". The record: of 2,894 `board.py status ... waiting-agent` commands in the
first project's transcripts (`statuscmds.py`), 2,892 name a role and 2 a ROLE-N; the real girsa-verifier-4
(43cad038) set one wait in that session, on girsa-ui-steward. Seen if never fixed: a session that waits on
girsa-builder-4 the way it is taught (`--waiting-for girsa-builder`) is not told at its finish - #953 again. A line
where a wait is taught (the briefs, the usage, REFERENCE) would close it; the means is the owner's.

LOW 2 (R5). `address_role` (board.py:220) answers what `_base` (board.py:796, on main) answers: the same over 16
shapes (`r5probe.py`: a role, ROLE-N, ROLE-04, ROLE-4-5, ROLE-, another role's, "", None, another project's ...). And
`Live._read` (board_server.py:702) takes a running session as a second session by its name's shape alone, where the
watch's `rings()` asks `_second_session_role(name, sid)` (board.py:1163), its transcript's role too. Seen if never
fixed: two readers of one form, a change to one leaving the other; a session named ROLE-N by hand without its role's
agent drawn on the page as that role's second session while the watch never rings it (none on the record now).

NOTE 1. `--waiting-on`'s check now takes a message's `for` before its `to` (board.py:206). On the first project's
Board 8 of the 19 status rows with `waiting_on` (12-16; girsa-builder on messages for girsa-verifier-2, girsa-verifier
on one for girsa-builder-3) name the role with a message for its second session (`waiton.py`): the old rule took them,
the build refuses them, its error naming the session. That steers those waits to the form LOW 1 needs.

NOTE 2. `own_address` under pi is not built (AS BUILT); the architect's condition 1 (#1460) named it beside
`_session()`. Its effect holds: under pi there is no CLAUDE_CODE_SESSION_ID, so it returns the role, the one reader's
own rule (role_sessions.py:74, "Under pi: the role"). The architect's word on it is not on the Board (messages naming
`own_address` since 12-19 00:00, read).

NIT 1. A startup's start row has no `name` key, where the plan says `"name": null` (case953cli.sh's row 2). Every
reader takes `e.get("name")`.

## The plan's parts (R64)

- board.py (`_session`, `finished`, corners by address, `tell_waiters`, `sessions`, `corner_reminder`/`_say_corner`),
  board_hook.py (`name`; Board #116 A's message), board_server.py (the lines, the stall, `quiet`, the pill, `Live`),
  statusline.py: in the build. land.py: unchanged, its `corner` call reading the caller's address (AS BUILT).
- role_sessions.py `own_address` under pi: not built - NOTE 2.
- Tests (all in tests/test_board.py, AS BUILT), notes/session-requests/mutations.json and the manifest's entry,
  docs/REFERENCE.md, README.md: in the build.
- .claude/commands/finish.md's line on telling waiters: owed - the builder's REQUEST to the operator at the landing
  (#1501's last line).

## Net lines and R5 (R54)

Product: board.py +122 -26, board_hook.py +40 -3, board_server.py +62 -8, statusline.py +1 -1 - net +187. Tests +337,
rows +52, manifest +11, docs +23 -3 (`git diff --numstat 71e1791 b0b18cb`). R5 searches at b0b18cb: `git grep -n -E
'\\d\+|-\\d'` over mishmeret/*.py found `_base` (board.py:796), `role_sessions.address` (:78) and role_usage.py:588's
form - LOW 2; `address_role|role_sessions.address(` found `_second_session_role` beside `Live._read` - LOW 2. The
messages go through `send`, the one writer; `sessions` reads `session_rows` and `address_of`, the one reader - no
second path there.

## The round (#1509) at 07cf3e4

On my #1506; builder-session-requests at 07cf3e4a9d4fa5c01b74dfa2b406ae2e6e361c2d (`git rev-parse` in the copy), its
code; bd7108e after it is the builder's state and log alone. Runs in `<scratch>/sq2/`, clones at 07cf3e4.

**Verdict: READY TO LAND** at 07cf3e4. LOW 1, LOW 2 and NIT 1 are answered; NIT 2 does not block it.

- The gate, frozen form: 456 passed.
- The drill, both rows files alone (`--only notes/session-requests/mutations.json notes/miss-rows/mutations.json`):
  baselines passed (4 selections, red 0), then RED 111 (53 and 58), GREEN 0, faults 0. Read by their `E` lines:
  s51 and s53 on the hint's exact words (the test's list holds ex-builder-5 on ex-verifier-4's session, which s53's
  reader by the name alone takes), s54 on the unread list raising, s35 on ROLE-N rows kept by their name alone
  (ex-builder-9 among them), m7 on the new `--of ex-nobody-2`.
- LOW 1: `status --waiting-for ROLE` prints which of ROLE's second sessions run and the told form. Through
  `board.py status` as a process (`hint.sh`; no role variable, as from the reviewer's terminal; a stub `claude`
  first on PATH printing the list's form with girsa-builder-4 on its real session): `--waiting-for girsa-builder`
  prints "girsa-builder-4 running too: a wait on its work names it (--waiting-for girsa-builder-4) - its finish tells
  a wait on it, not one on girsa-builder"; `--waiting-for girsa-builder-4` and `girsa-ui-steward` print none; rc 0
  each. Usage and REFERENCE say a wait on a second session names it. The four briefs' line: owed, a REQUEST to the
  operator at the landing (the plan's THE ROUND).
- LOW 2: `_base` removed, its three callers on `address_role` (16 shapes the same, above); `Live._read` and the new
  `running_second_sessions` by `_second_session_role`. `round.py` on the real list (12 rows) and with girsa-builder-4
  (5b359cc2) and girsa-builder-7 (on the verifier's transcript, 43cad038) added: -4 kept, -7 dropped, in 8 ms.
- NIT 1: AS BUILT says it. NOTE 2: put to the architect at the landing (THE ROUND).

NIT 2. The hint does not leave out the caller: a second session waiting on its own role (girsa-builder-4,
`--waiting-for girsa-builder`) is told to name girsa-builder-4, itself, which `set_status` refuses. Read at board.py's
status branch (`others = running_second_sessions(args.waiting_for)`), not run: a session as girsa-builder-4 needs
MISHMERET_ROLE, which the guard refuses (R29). Seen if never fixed: that one wait is pointed at its own session.

Net: the round's product +25 -12 (board.py +23 -11, board_server.py +2 -1); since 71e1791 +249 -49, net +200; tests
+24 -3. R5: the round removes a reader and reuses `_second_session_role`; `running_second_sessions` reads
`live_agents()`, the one reader.
