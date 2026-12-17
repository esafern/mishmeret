# The status-report skill's three additions (#1199; #1174, the operator's A and WHEN in #1175): READY TO LAND

Branch builder-status-report-adds, head 58eef49dff98e0c15bf38b0105edff050390be4a (`git rev-parse`), one commit on main
4213100; main is one notes commit past it, f8c2925 (`git merge-tree --write-tree main 58eef49` rc 0). One file,
mishmeret/skills/mishmeret-status-report/SKILL.md, 9 lines added and 4 removed; the widest added line 116. No plan
file: the piece is #1174's three lines. Every run is in `<scratch>/sr/`, on copies (`git clone -s`, checked out at the
commit): g/ and mu/ at 58eef49, m/ at 4213100.

## The case (R1)

#1174 (the builder's read of the skill on the suite's "re-read the shipped skill mishmeret-status-report: board.py
changed after it"): three things board.py records that the report does not look at. Each counted on the record:
- M71, a waiting corner's message: status rows with `waiting_on`, 7 of 1,219 on Mishmeret's Board, 15 of 7,740 on
  the first project's (lastrow.py; the jsonl read alone).
- M75, who holds main: 272 hold or release rows on Mishmeret's Board, 3,152 on the first project's, which holds main
  as this is read (girsa-demo-operator, 08:45:18).
- M73, a message for a second session: none on Mishmeret's Board (the builder's "the record holds no message with a
  for today" is true of it), 112 on the first project's since 2026-12-16 10:43:25 - girsa-builder-2, -3, -4 and
  girsa-verifier-2, -3, -4 - none open now. The skill ships there, so the case occurs.
- The warning: on m/ (main), `tests/test_shipped_skills.py` 6 passed, 4 warnings, one of them "re-read the shipped
  skill mishmeret-status-report: board.py changed after it".

## The build

- THE MEASURE, RE-RUN: on g/, `tests/test_shipped_skills.py` 6 passed, 3 warnings - push-and-pin, review and
  sessions; the status-report one gone. (#1199 says "the other two, mishmeret-review and mishmeret-sessions, stay": three
  stay, push-and-pin too - NIT 1, the message's, not the commit's.)
- THE GATE: `land.py gate --tree <scratch>/sr/g`, f7c1d49's land.py from this worktree: exit 0, "411 passed, 3
  warnings" (the gate at 0612347, #1193: 4 warnings); g/'s status empty after it.
- THE CASE, RUN - each new sentence against board.py at 58eef49 and the records:
  - The hold: "the last `hold` row with no `release` by its role after it" against `board.held()` at every prefix of
    each record that ends at a hold or release row (holdrule.py): Mishmeret 272, differ 0; the first project 3,152,
    differ 0. The rule is held()'s (board.py:348-357): a release by another role leaves the hold standing.
  - The corner's message: set_status writes `waiting_on` (board.py:177-178); statuses() keeps it across rows without a
    state (:205-207), so "each role's corner, its last `status` record" (the skill's older words) could miss a wait whose
    last row carries no state: 0 such rows on either record (lastrow.py) - not a finding.
  - The held message: send writes `"for": ROLE-N` (:1065). On a scratch Board (`<scratch>/sr/b73/`), a message sent
    `--for mishmeret-builder-2`; `board.py inbox --role mishmeret-builder --all`, run by this role, lists it "for
    mishmeret-builder-2, not this session"; without `--all`, "1 open for other sessions of mishmeret-builder (--all)".
- THE MUTATIONS (R35; the builder wrote none - the prose has no test but the names check), each alone on mu/, the
  file restored after: `inbox --role ROLE --all` to `--every`: RED, test_each_shipped_skill_names_only_what_the_code_has
  _and_says_it_is_mishmerets, "E AssertionError: ('mishmeret-status-report', ['board.py --every'])"; `board.py inbox`
  to `inbax`: RED, the same test, "['board.py inbax']". The names `waiting_on`, `hold`, `release` and `for` are outside
  that check (no `x.y` form, no script); each was read in board.py above.
- R64, #1174's parts: M71 in step 3 and item 4; M73 in step 3 and item 3; M75 in step 3 and item 4 - all in the
  diff. The commit clears the warning (above).

## Findings

NOTE 1 (R5, DON'T REINVENT THE WHEEL). The Board's own view already computes all three: board_server.py's
`board_view()` returns `held` (`board.held(events)`, :887), each role's `waits_on` - the message, with its `done` -
(:883, `waits_on()` :836-838), and each role's `unacted` messages, each with its `for` (:880). The page shows the hold
("Main held by ... since ...", :310) and the wait. The skill has the reader derive each by hand from board.jsonl, a
second copy of three rules. Searched for a command that prints them instead: `board.py corner` prints only an old
corner's reminder (`_say_corner`, :1310); `waiting-for` the role a corner waits for, not the message (:1548-1551);
`quiet` the server's stalled roles; `inbox --all` the held messages (the skill names it). Today the hand rules match
board.py (above). If never changed: the next change to held()'s or a corner's rule leaves the skill's words behind
until test_shipped_skills' warning has the skill re-read. A line naming `/api/board`'s `held`, `waits_on` and
`unacted` (the server running) would be the one path. Not blocking.

NIT 1: #1199's "the other two ... stay" - three stay (above). In the message only.

THE VERDICT: READY TO LAND at 58eef49 - NOTE 1 and NIT 1, neither blocking.

R54: net code +0; the skill's prose +5 lines. R5: board_server.board_view() (found: NOTE 1), board.py's corner,
waiting-for, quiet and inbox commands (only inbox prints one of the three; the skill names it).

## The landing

LANDED 00afffa0..590f6894: f316c5a and 58eef49 give one `git patch-id --stable`, 7c991fffc6e2; f316c5a is on main
(`merge-base --is-ancestor` rc 0). After it, 590f689, notes/PLAN-STATUS-REPORT-ADDS.md alone (34 lines, the plan
written at the landing): its account of this check read, true to it; NOTE 1 named there as left. Checked, no escape.

## Scratch

`<scratch>/sr/`: lastrow.py, holdrule.py, mutate.py and their outputs; g/, m/, mu/ (the copies); b73/ (the scratch
Board). Deleted at this check's end.
