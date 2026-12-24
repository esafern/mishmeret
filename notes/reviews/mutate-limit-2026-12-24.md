# mutate.py's time limit (#2311): the build, checked at 96c9468b (2026-12-24)

operator-mutate-limit at 96c9468b1c0e461284f98f018d81685cac93abf8 (one commit on main 7909a80f). A small in-lane fix;
plan and build together. The case: a mutant can make a test wait for ever, and one hung a sweep 44 minutes in silence
(#2308, #2310).

Verdict: **READY TO LAND** (#2311), no finding.

## What it does
guard-measure/mutate.py runs each pytest in its own process group (`start_new_session`), reads it with
`communicate(timeout=LIMIT=1200)`, and kills the group in a `finally` after every run - so a hung mutant is TIMEOUT
(neither RED nor GREEN; the sweep's exit is 1 and the next row runs), and a test's own plain child does not outlive its
row. drill.py drops its `Timed` subprocess stand-in and sets `mutate.LIMIT` to its own instead. Three rows in
self-check.json, one test, a line in SKILL.md.

## What I ran, on a clone at 96c9468b
- tests/test_guard_measure.py and tests/test_mutation_drill.py: 8 passed.
- The scripts' own check (THE SCRIPTS' OWN CHECK IS DRILLED): all 24 rows of self-check.json, each RED, the baseline
  passing first. The three new rows each RED at the new test's own assertions - the limit removed reads a hang as RED
  not TIMEOUT; the except narrowed lets TimeoutExpired escape; `p.kill()` for `killpg` leaves the child alive.
- The new test (read and run): LIMIT set to 10 s, a mutation that makes the planted test spawn a 30 s child; the row is
  TIMEOUT at the limit, the child is dead within 5 s, and the second row runs RED.

## The three points raised
1. The group is killed after a normal end too: in the two files I ran, nothing counts on a child outliving pytest.
   The whole suite is the landing gate's; I did not run it (low resource mode on since 02:02).
2. A child a test starts in a session of its own is outside the group and still outlives the row - left, as stated.
3. The verifier's own drill runner (.night/verifier-keep/c26/parts.py) names neither `Timed` nor `mutate.subprocess`,
   so removing `Timed` does not break it when the drill's head moves past this.

## Size and reuse
+67/-24 over five files; mutate.py the heart. No second path built for an existing one; `killpg`/`start_new_session`
replace the old outside-the-process timeout. Not run: the whole suite, a true 20-minute hang (shown at 10 s), Linux.
