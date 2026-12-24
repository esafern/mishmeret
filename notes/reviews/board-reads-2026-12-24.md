# M96, board.py show / held / wait (#2309): the build, checked at bbe5ceee (2026-12-24)

builder-board-reads, rebased on the fence landing: bbe5ceee2580d026b8bf4d380832ae7b8dd57259, two commits on b938e8a3
(4ff327d3 the build, bbe5ceee a test refinement so the limit test fails fast instead of sleeping). plan+build together
(~110 lines of board.py). The code is a0b9cd5d's: `git diff` of mishmeret/ and tests/ against each parent main has the
same patch-id (525d87a5638a) at both.

Verdict: **READY TO LAND** (#2309, #2329), no finding.

## The case (occurs, large)
The plan's report counts, on the agents' one-time scripts (2026-08-03..2026-12-23): 3,158 shell wait-loops with a
`sleep` (851,536 output tokens), 4,020 scripts parsing board.jsonl by hand to re-read a done message, and 406 loops
with no limit that can run on after their session forgets them. The verifier writes these loops itself (its waiters).
The token saving is small beside all output (~0.1%), but the no-limit loops and hand-written readers that break on a
record-shape change are the point. The design leaves out a wait on a commit or on several things at once.

## What I ran, on a clone at bbe5ceee
- tests/test_board.py (the three new/changed tests) + tests/test_mutation_drill.py + the modified test_guard case
  (test_a_notes_move_of_main_is_refused_while_another_holds_main): 9 passed, in 6.6 s. No real wait: time.sleep is
  stubbed and --timeout is 0.000001, so the hang the builder warned of cannot happen; the wait tests cap at two looks.
- notes/board-reads/mutations.json, 18 rows (r1-r5, w1-w13), each RED, the baseline passing first (selection
  tests/test_board.py -k "shown_by_its_number or a_wait_ or old_corner_to", as the drill manifest records). Script
  c30/m96_check.sh.

## Reuse (R5) and design
`told()` is extracted as one printer for both `inbox` and `show` (no second path); `held` prints
hold_refusal(held(), None, None), the same words a landing's refusal shows. `wait` takes a required one-of group
(--main/--file/--text/--port/--gone), `awaited()` returning a description and a predicate; it runs no command given to
it, so the role guard reads nothing new (--gone takes a pid or words, a line with `--gone` left out so a waiter does
not match itself). A pid is matched with its start time (reuse guarded by `& first`), a port's PermissionError is "may
not reach" (the fence), a failing `ps` is said not waited on.

## The plan's parts (R64)
- Items 1-4 (show, held, wait's five things, hold_refusal's "(board.py wait --main)") - in the build (board.py,
  test_board.py) and each pinned by a RED mutation.
- Item 5, the core brief's one line naming the three - the operator's (mishmeret/briefs/core.md), NOT in this build.
  Owed: carried until its commit is on main, then checked as its own piece (R58). Told the operator (copy) and asked
  the builder to confirm the handoff.

## Size
board.py +106, test_board.py +101, test_guard.py +3 (+202/-8 code), plus the drill manifest/overrides rows and the
REFERENCE lines. Not run: the whole suite (the landing's gate runs it).
