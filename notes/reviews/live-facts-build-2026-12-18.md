# Rule reach 2, live values read, not kept - the build's check (mishmeret-verifier)

The build: d0f96f85616dd986da5ce1109df71c258084efb1 on builder-rule-reach-2 (#1428), its final commit; f0876fa after
it is the builder's state and log alone (`git diff --stat d0f96f8 f0876fa`). The plan: notes/PLAN-LIVE-FACTS.md,
revised on my #1425 at 400bd31 (notes/reviews/live-facts-2026-12-18.md, READY ONCE REVISED at 4ca4ce3). The diff
from main's f273d05 (`git diff --numstat`): board.py +109 -1, size_report.py +27 -3, tests +139, the shipped
status-report skill +4 -2, README,
docs/REFERENCE.md, the drill's manifest (`--because "Board #80 A"`), notes/live-facts/ (hist.py, facts_proto.py,
mutations.json). role_guard.py, rules.py and board_server.py are unchanged (`git diff --stat`, empty): no rule 45, no
server section. Every run below is on a clone of d0f96f8 under the scratchpad (`lf2/`), or reads only.

## The revision, read (my #1425)

Each finding is in the plan at 400bd31 and the build: MEDIUM 1 - Design 2's root is `config.main_clone(HERE)`'s
folder, nothing added to project_shim; LOW 1 - Design 3 states hist.py's rule (pid inside parentheses too, `head
is/at` named); LOW 2 - the lane check's test (tests/test_own_project.py), its row and the call go in the REQUEST,
written and run on a copy of main after the landing (owed, below); NOTE 1 - the five history forms are test cases;
NOTE 2 - the REQUEST names the import; NOTE 3 - facts_proto.py kept. Board #114 (refuse or warn) is open; the build
is the same either way.

## The case, run

- THE ONE PATTERN (`hist2.py`): the build's `size_report.LIVE` against hist.py's - pattern text and flags equal -
  and `live_values()` against hist.py's own match over every added state line on main: Mishmeret 7,219 lines, 256
  matched by each, 0 lines differing; the first project 28,573, 213 each, 0 differing. The URL rule differs in
  form (a space for hist.py's `<URL>`) and in no result.
- THE READ, ON THIS MACHINE (`facts2.py`, the build's `facts(mine=<the main clone>)` and `facts_report`): Mishmeret
  main e27e4b5, origin/main 499cb0d, Board 8451 pid 38902, f7c1d49 in 4 trees and e31e0af in 1; Norm a8a371a,
  d3e06bb, Board 8452 not running, 943c99a in 2; the first project 8c90fa0, 7b3cb50, Board 8450 pid 18220, 93798aa
  in 1, 15a2e06 in 7, 5f8c0e4 in 6; 0.25 s. My own read of the same (`facts.py`, kept from the plan's review: the
  skill's pin() and grouping, lsof) gives each figure the same.
- MEDIUM 1'S CASE: a pin worktree of a scratch clone (`p/.pins/d0f96f8...`, a worktree of `p`), MISHMERET_DIR
  unset, `facts()` with no argument: HERE is the pin's mishmeret/, `config.main_clone(HERE)` the clone; one row, the
  clone's own (its pin f7c1d49 in 1 tree), no project of `~/work`. The fault my review ran is gone.
- THE ROW (`rows.py`, the build's `report()` on the main clone's files as they stand, the operator's state with its
  uncommitted edits): 7 LIVE VALUE lines - the builder's 12, the operator's 7, 9, 20, 30, 32, 33 - and `over` []:
  `--check` does not move. Mine has none (b73d123 rewrote my line).
- The tests read: test_reports.py's 16 stated forms (the five history forms among them) and 10 left; the row's test
  (a STATE file's lines, a NOTES.md line not read, never in `over`); test_board.py's facts test on placeholder trees,
  with `config.main_clone` stubbed to answer for `bd.HERE` alone, so the default root is pinned too.

## The gate and the mutations

- The gate at d0f96f8, frozen form, a fresh clone (`b/`): exit 0, "448 passed, 13 warnings"; its status empty. So
  the whole suite passes after the README and REFERENCE rephrasing, which #1428 had not run again.
- The 34 rows through the drill (`--only notes/live-facts/mutations.json`, a fresh frozen clone `f/`, the manifest's
  selections, 334 s): "rows 34: RED 34, GREEN 0, apart 0, EXIT 0, faults 0, timeouts 0". By failing test: the
  pattern's 15, the facts test 14, the row's test 4, and f15 ("facts not a read") at the command classes' test
  (test_a_roles_session_writes_to_the_board_only_as_itself), its own. f10, "the verb roots at the cwd", is MEDIUM 1's
  line taken out: RED.

## R5

`facts` takes the status-report skill's discovery (its pin() and grouping, .claude/skills/status-report/SKILL.md
item 4) into shipped code, which the plan names; the operator's skill moves to it by the REQUEST. `_git_out` is the
module's own wrapper where board.py had one inline git call (:776); its `--git-common-dir` is `config.main_clone`'s
command, kept apart because `facts` must skip a tree outside git, where main_clone returns the tree itself. lsof is
new to the shipped code: no reader of a port's listener existed (`git grep -c lsof f273d05 -- mishmeret/ .claude/`:
rc 1, no file).

## Findings

NIT 1. docs/REFERENCE.md:365 lists the forms and then "`pid N` - not right after "(" or "-", ...", which reads as
the whole list's rule. It is the pin forms' alone, and only for the pin word itself: run on the build, "(pid 21466)",
"(origin main 499cb0d)" and "(main is f273d05)" are each found, and "(own pin f7c1d49)" is found as "pin f7c1d49";
"(pinned f7c1d49)" and "-pin f7c1d49" are left. If never fixed: a reader writes "(pid N)" believing it passes, and
is refused. The plan's Design 3 (400bd31) has it right; REFERENCE can say it as Design 3 does.

## R64, the plan's parts

- In the build: board.py, size_report.py, the shipped skill, tests/test_board.py, tests/test_reports.py, the rows
  and the manifest entry, facts_proto.py, README, docs/REFERENCE.md. project_shim.py: nothing, by MEDIUM 1's fix.
- Done before: the builder's state line (0ba9c96).
- Owed, each by the plan's record, at the landing: the REQUEST to mishmeret-operator - the lane check's call, its
  test in tests/test_own_project.py and its row, run on a copy of main; the Mishmeret status-report skill's line;
  the refusal's word by Board #114 - and condition 5, each role sent its own lines.

## The verdict

READY TO LAND at d0f96f85616dd986da5ce1109df71c258084efb1, with NIT 1 (not blocking; a notes-only fix of it does
not come back). The case runs: the one pattern is hist.py's on every line of both histories, the read gives this
machine's projects as an independent read does, MEDIUM 1's clone case is fixed, the row leaves `--check` alone; the
gate passes whole; every row is RED at its own test. Net code lines (`git diff --numstat f273d05 d0f96f8`):
board.py +109 -1, size_report.py +27 -3; tests +139. Owed at the landing (R64): the REQUEST to mishmeret-operator
(the lane check's call, its test and row; the Mishmeret skill's line; the word by Board #114) and condition 5's
messages - the call and its test are checked as their own piece when they land (R58).
