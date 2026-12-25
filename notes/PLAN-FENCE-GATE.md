# A landing's gate from inside a fence

2026-12-25. The architect's conditions 51, 52, 55 and 56 (notes/design/gate-in-a-fence-2026-12-25.md), and the
reviewer's Board #198 A: the fence's own tests are left out inside a fence, and only there; each landing says how many.
Revised after the verifier's READY ONCE REVISED (#2682) and the architect's two lines (#2680).

## The case

land.py runs the gate in the role's own shell and stops at any red test. Inside a fence 103 tests are red: 97 make a
fence, which macOS allows in no other, and 6 start pi on the reviewer's folder, where a fence lets it write nothing (the
architect's run, #2642; the verifier found the same 103). So a fenced role lands no code, and neither the builder nor
the verifier can be fenced. On main since 12-24: 29 commits of code (the architect's count).

## The shape

- 51. `fence.inside()`: macOS's own word on this process, `sandbox_check(getpid(), NULL, 0)`. `boxed()` in
  tests/test_fence.py leaves a test out where macOS refuses the second fence AND inside() says so. Any other refusal
  fails, as today. Where macOS cannot be asked, by any error, the answer is no, and the test fails (#2680).
- 52. land.py prints `N tests skipped; this gate ran inside a fence`, before it compares the branch with main: N is what
  the branch's record has as skipped, printed only where inside() says so. Two facts, joined by no reason (#2680): a
  project may skip tests for reasons of its own. The first project's tree has 41 lines that do (the verifier's count).
  NO ROW ON THE BOARD, which 52 first asked for: land.py writes none for a landing, and it would have no reader
  (#2680). The lander's message to the operator carries the line.
- 55. `pi_run` in tests/test_pi_role.py gives pi a folder in the test's own scratch, always; the two tests that named
  that folder by themselves no longer do. A test of the fence itself keeps the fence's, which its words set.
- 56. mutate.py's `run()` answers `0 WITH NO TEST PASSED` where pytest exits 0 and its last line counts none passed. No
  baseline and no RED takes it, and the drill, which calls the same `run()`, reads it the same way: `EXIT ...`. Under
  `-qq` pytest prints no such line, so a selection with it stops too, in words; no stored selection has it.
  A ROW WHOSE OWN TEST IS LEFT OUT reads GREEN when another test of its selection passes, the word for a rule with no
  test (the verifier's LOW 1, run on `u7`). So at exit 0 `run()` gives pytest's counts, without colors and time, and
  the baseline and each GREEN print them: `GREEN u7 ...  2 passed, 2 skipped, 171 deselected`.

## Measured, on a prototype

- The whole suite inside the builder's own true fence (`fence.py mishmeret-builder`, its text, PID=0): 644 passed, 99
  left out, none failed. The 99, by pytest's reasons: 97 in test_fence.py, one each in test_hand.py and
  test_pi_role.py, all for the fence. The 97 are the 96 of main today and this piece's own.
- In a fence that closes NOTHING macOS makes a second one, so the piece's test uses one that closes a folder.
- Outside: the tests touched pass; none is left out.

## Files

mishmeret/fence.py, mishmeret/land.py, mishmeret/skills/mishmeret-mutations/mutate.py, tests/test_fence.py,
tests/test_guard.py, tests/test_guard_measure.py, tests/test_pi_role.py, docs/REFERENCE.md,
notes/fence/mutations-gate.json, .claude/skills/mutation-drill/manifest.json (its entry; Board #80 A).

## The tests

- boxed() in a process of its own, eight ways: outside and inside, with macOS's program, one that refuses every fence,
  one that makes every fence, and with macOS not to be asked. Left out inside where it is refused, and nowhere else.
- land.py's line: said inside with its count, not said outside, nor inside where a test is deselected and none skipped.
- mutate.py: a selection wholly left out stops at the baseline; the same with one that passes goes on, its counts said,
  in pytest's colors too.
- Each rule's row in notes/fence/mutations-gate.json, RED where it is checked.

## Not in it

- 53, 54, 57 and 58 are the roles' to do, no code. A landing made from inside a fence, by the hand, is not tried here:
  it is seen at the first fenced builder's own.
- From inside a fence land.py does not see a test of the fence that a branch skips FOR GOOD: it is skipped on main's
  side too (the verifier's run of compared()). A deleted one is refused, by the names before the hold. A gate outside
  finds the other: the verifier's at each piece of code (53), and the operator's before the pin moves (54).
- land.py's `--because` with a word for each question (Board #197 A): the next piece.
