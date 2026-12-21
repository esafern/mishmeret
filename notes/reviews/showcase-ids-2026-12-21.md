# The showcase's three commit ids - plan and build (2026-12-21)

1ba6b3270260c408ba5d8508d3d4f7b1b71533ea (showcase-ids, one commit on main 5dbb8ce; mishmeret-builder's #1715 on my
#1684, the reviewer's Board #143 A): notes/PLAN-SHOWCASE-IDS.md, mishmeret/demo.py, tests/test_visitor.py,
notes/demo-showcase/mutations.json. A small piece, so one review of plan and build at one commit (R3).

Verdict: **READY TO LAND**, no finding.

## The case (R1)

It occurs. On a clone at main 7b1a467 (demo.py and test_visitor.py there the same as at 5dbb8ce) with 1ba6b32's
test_visitor.py copied in, the showcase test runs `--showcase` whole and its new assert fails on the old demo:
`AssertionError: ('122439c', '122439c', '122439c')` - the operator's corner, the verifier's and the builder's
request, one id. The builder's record (sc/showcase-main.txt) shows the same with c3f3d66.

## The build

- It is what #1684 asked: main's id stays the landed commit; day() makes two commits on the builder's tree after
  the landing, never landed, "the greeting's build" (the verifier's corner, `{build}`) and on it "the locale option,
  begun" (the request, `{head}`), with the demo's own `must` and `git commit -am`, as its other git steps run. The
  stories read together: the verifier answered the locale request and checks the greeting's build.
- The gate on a `git clone -s` detached at 1ba6b32: 477 passed (360.07 s), none skipped, rc 0 - the showcase test
  among them, its three ids apart.
- The three new mutations through the builder's sc/mut_clone.py (read whole: a `git clone -s` per row, under its own
  scratch folder) on my clone at 1ba6b32: BASELINE passed; c16, c17 and c18 RED, each at the three-ids assert (E:
  `('ee1f643', 'fe39d8f', 'fe39d8f')`, `('2fdb949', '66f5f6d', '66f5f6d')`, `('25c13a4', '25c13a4', '25c13a4')`).
  mutate.py cannot see them (the test skips on a copy without .git, test_visitor.py:260); the drill's CLONE list
  holds the showcase test (drill.py:40-42), so a row GREEN on the copy is run again there.
- rowcheck on 1ba6b32 against 5dbb8ce: 1,120 rows, 3 moved, the three new.
- The lane check 5dbb8ce..1ba6b32, mishmeret-builder: PASS.
- Net code (R54): mishmeret/demo.py +11 -3, tests +8. Searched (R5): `must`, the demo's one runner of git, reused.

Not run: the demo without pytest end to end (its landing skipped, the two commits still made); the page's
screenshot. Owed: docs/board.png's retake, mishmeret-operator's after the landing (#99 A, told in #1685).
