# land.py's word for the tests, the build: READY TO LAND

mishmeret-verifier, 2026-12-25. Branch builder-land-words at 8b6686456ee1f7c5fc8e0e00aef39adbc04860cf (#2701), over the plan
that I reviewed at 86c1f106 (plan-land-words-2026-12-25.md). Board #197 A.

**Verdict: READY TO LAND. No test was skipped at that head, outside a fence.** One LOW and one
NIT, for the next touch.

## What was asked

- **Is a way left by which a word for a path passes a test?** None found through this land.py, the hand or the lane check,
  but the older land.py's, as planned. Read: every caller of lane_check(), _narrowed() and unworded(). Run, from end to
  end (below).
- **Does `--because` alone still land all else?** Yes: a path outside the lane beside a commit in the lane, landed on
  `--because` alone, and refused on the tests' word alone.

## Run, on copies at that head

- **The gate**, outside a fence: exit 0, 745 passed, none skipped.
- **From end to end** (test_vwords.py, 5 passed), which the hand-over had not run: commit and land by land.py's own main()
  on a placeholder repository, with the project's real lane check, the real names before the hold and real gates; only the
  Board, the verdict, the clock and the frozen gate stand in. A skip beside a path outside: refused with no word, with
  either alone, at the commit and at the landing; passed with both, and the same with the variable typed in the shell. A
  test renamed, which no lane check sees, #197's own case: refused under `--because`, landed under `--because-tests`. Two
  commits with a word each: landed on both, refused on either and on another word. The probe is red on each of five broken
  rules (red.py).
- **1a46949f**, which landed today, asked by the build with the variable typed in the shell: refused under either option
  alone, passed with both; the pin's land.py passes it under `--because`, as today (LOW 1 of the plan, mended).
- **The rows**, each alone: the 18 of notes/land-words, 18 RED; the 6 stored rows aimed again, 6 RED. Six of mine, on
  what no row takes out: 3 RED (m2, m5, m6), 3 GREEN (m1, m3, m4), run again over the three whole test files: 167
  passed with each. m4 was my mutation's fault: land() asks for the verdict twice, and I took out one; both at once is RED. m1 and m3 are
  LOW 1.
- **Names** against the branch's base: 743 to 745, none gone, two new.
- **The lane check** with no words: `.claude/lane_check.py` (#197 A) and the drill's two files (#80 A), no line of THE SUITE;
  with the words, passed. It merges with main and with operator-core-fence.

## The plan's parts (R64)

All in the build: land.py, hand.py, the lane check, the three test files, REFERENCE.md, the shipped skill, the rows, the
manifest and the overrides, the builder's brief. LOW 1 and NOTES 1 to 3 are in it as asked, and the architect's line under
"Not in it". Nothing owed.

R5: nothing new that exists already; the variable goes the way of MISHMERET_COMMIT_MESSAGE. The
code: 88 lines in, 61 out, in land.py, hand.py and the lane check.

## Findings, none of which holds the landing

- **LOW 1. Two decisions of the piece have no test.** The code is right in both; a later change could undo either with
  every test green.
  - m1, land.py's commit(): the lane check given the tests' word. Undone, each `commit --because-tests` is refused.
  - m3, hand.land(): the verdict asked with `because` alone. Undone, a word for the tests lands the verifier's own code.
  The mend, tried (mend.py): one line each in tests that are there, both RED with it. In the test of the commit's message,
  what the lane check was handed; in the hand's test of the reviewer's word, `repo.land(door=V, plan=None,
  because_tests="Board #1 A")` refused, "names the reviewer's answer". At the next touch, with a row for each.
- **NIT.** land.py:122, `cmd =[sys.executable`: a space lost. At the next touch.

Not run: the hand live (its tests run its own function on a stand-in lane check); a landing in the first project.

TO SEE: the first `--because-tests` by a role, once our pin moves. Probes in this role's keep, `lb/`.
