# The drill faster, and a run that can be stopped

mishmeret-builder, 2026-12-25. The design is mishmeret-architect's, notes/design/drill-record-2026-12-24.md, conditions
14-22, after notes/PLAN-DRILL-RECORD.md (M113). On Board #80 A. Wanted before 2027-01-15, the next whole run; if it is
late, January's run is made as the first was. Revised after the architect's #2727 (conditions 20-22) and
mishmeret-verifier's READY ONCE REVISED (#2729).

## The case

- THE RUN GROWS: 1,342 rows in the first run, 1,769 to run on main b1fef74f, some 100 more a day.
- A ROW COSTS 25 s by its selection and 3 by the one test that caught it last time (the design's 42 rows).
- That test is on the first run's record for 1,216 of the 1,769. Of the rest some 120 share a selection with a row that
  has one; the others have none until a row of their selection is caught in the run.
- A WHOLE RUN IS NOT ONE RUN. The first was 136, a drill() each, made by a script of 140 lines in the verifier's
  git-ignored folder: it replaces two of drill.py's functions from outside, keeps the baselines, waits while the
  computer is busy or main is held, and joins the parts. drill() itself loses every row when it is stopped.
- SEVENTEEN ROWS ARE NOT RUN ON MAIN (the verifier's MEDIUM 1): notes/demo-showcase's one test skips on a copy without
  .git. Since 1a46949f (M111) mutate.py says so, "0 WITH NO TEST PASSED", and the drill lists all 17 apart as a red
  selection. No drill has run since; January's would have been the first to show it.

## What changes

THE SHORT WAY (14-18)
- A row runs first the test that caught it last time, alone; with none on record, the tests that caught a row of THE
  SAME SELECTION, last time or earlier in this run, together.
- By the selection and not by the file, as the design has it (the verifier's LOW 2): each such test lies in the row's
  own selection, so a row that it catches is never one whose selection should be widened. Counted on the first run's
  record: by the selection 118 rows are helped, none by a test from outside its selection, 15 tests in the largest set;
  by the rows' own file 118 rows too, 33 of them by such a test; by the mutated file 404, 353 of them, 51 tests.
- RED is taken from it, pytest's exit 1 alone. A pass, a time-out or a test that is gone sends the row the long way,
  which is the drill's own, unchanged: its selection, the whole suite, the clone. So no GREEN is decided by it.
- Each such test runs alone on the unmutated copy first, once in a run; one that fails there is not used.
- A row marked `wide` last time, and a script's rows, run as now.

A RUN THAT CAN BE STOPPED (19, another way)
- Each baseline, each row (its "said" and "wide" with it), each script entry's rows when it ends, and each test's run
  alone is kept as it comes, a line in SCRATCH/kept.jsonl. The same command again goes on from there. A line cut by the
  stop is not read, and its row runs again. The record has the day the run began. When it is written the file goes.
- NOT KEPT, so run again at the next start: a red baseline, and a row or a script with an EXIT, FAULT or TIMEOUT, since
  whatever stops a run may end a pytest so (the verifier's LOW 1).
- `--baselines`, the skill's step 3, keeps its runs there too: step 4 made each of them again.
- USED FOR THE SAME QUESTION ALONE (20): another head, another `--only` or another drill.py is refused, and the refusal
  says which. The record it is compared with is the one it began with. A FROZEN with a tracked file edited is refused.
- ONE RUN IN A SCRATCH (21): the kernel's lock on the kept file for the run's life; a second start is refused in words.
  Each start has folders of its own, since a pytest that outlived a killed run is still in the old ones.
- `--hold CMD`: a shell command asked before each pytest run and each script. While it fails none begins, and those
  that have begun end. The verifier's own reasons (LOW RESOURCE MODE, main held, the clock, a replay) stay in a script
  of theirs, as CMD. What it prints is said when it changes, with the time, and that the run goes on (22).
- So a whole run is one run, with one record, and there are no parts to join.
- A worker takes the next row when it is free. Until now the workers waited for the slowest of each batch.
- The skill says where the scratch lies (a folder that a reboot leaves, outside every repository) and how a run is
  stopped cleanly (LOW 4; the third question).

A RED BASELINE RUNS AGAIN, ALONE, before any row is read by it (MEDIUM 2): one red beside the others may be the load's
(#1560), and believed at once it sets apart every row of its selection, or leaves every GREEN of the run unchecked.

A SELECTION `["clone"]` (MEDIUM 1): the row runs CLONE's tests on a clone, its baseline the clone's own; green there,
the whole suite. The showcase's 17 rows have it. They are no longer `wide`, which asked each month for a selection that
cannot be widened, and no longer run the whole suite on their way.

## The prototype, measured

- 42 random rows of main b1fef74f, 30 with a test on the first run's record and 12 without (today's rows stand 69 to
  31), by main's drill.py and then by the prototype, 3 workers each on one frozen clone: 735 s, then 125 s, each test's
  run alone counted in. All 42 RED both times, 31 of them by the short way. In 40 the same test is named; in 2 another
  test that also sees the row. That prototype chose by the mutated file; THE BUILD'S FIGURE is below.
- WHAT IT DOES NOT HOLD: a GREEN or a `wide` row, of which the 42 had none and the first run 5 and 20. Each runs the
  whole suite, some 11 minutes. The baselines come on top too, the same as before.
- d55 was GREEN first (a kept line written on the end of a cut one): the head was written again at each start, and took
  the harm. It is kept once now, like any other line.

## The build, measured (2af75f24)

- THE SAME 42 ROWS, 3 workers: 125 s, all RED, 30 by the short way. Main's 735 s is the figure above, not run again.
- A REAL RUN STOPPED: the showcase's 17 rows, 2 workers. Held, it kept 6 rows and began no other, with no pytest left
  under it; a second start was refused; then it was stopped, and begun again. The second start ran the other 11 rows in
  40 s and no baseline again, and wrote one record: 17 RED of 17.
- THE TRIAL'S FIRST SCRIPT STOPPED THE SHELL ROUND THE DRILL and not the drill, which went on; the next start was
  refused by the lock, as it should be. Who stops a drill stops the pid of drill.py itself.
- The count "by the short way" is of the rows run since the start that prints it, and says so.

## Asked of mishmeret-architect, and answered

Condition 19 asked for the script that joins the parts, beside drill.py, with its test, named in the skill. With the
above nothing makes parts. YES, 19 is met by it (#2727), with the three conditions above, 20-22.

## Tests

On a stand-in for pytest, so that each rule is judged by the runs it makes:
- (18) a row whose old test no longer sees it, and another does, is RED by the long way; one that no test sees is GREEN,
  by the long way alone; a test that fails alone unmutated is not used. A time-out is no RED; a `wide` row runs as
  before; a new row tries the tests of its selection alone, one learned in this run among them.
- A row whose selection is the clone's runs there, and the whole suite only when green. On the placeholder tree too.
- A baseline red beside the others runs again alone; one red twice sets its rows apart.
- A run stopped twice makes no row twice, and its record is whole and of the day it began; each start has folders of its
  own; a time-out and a red baseline run again.
- What was kept for another head, `--only` or drill.py is refused by name; an edited copy is; the last record is the one
  the run began with, though a newer one lies there; a file that is no record is not kept as the last.
- A second start is refused while the first goes on. The baselines run by themselves are the run's.
- No run begins while the hold fails, and a wait says why once.
- Rows d44-d71 of notes/mutation-drill/mutations.json; d36, d39 and d43 aimed again in overrides.json.

## Files

.claude/skills/mutation-drill/drill.py, SKILL.md, overrides.json, manifest.json (Board #80 A);
tests/test_mutation_drill.py; notes/mutation-drill/mutations.json.

## The mends, on a branch of their own (`builder-drill-mends`)

The build landed as M114 (989640b1..02e6311e). What the verifier's READY TO LAND left open (#2733), before the first
whole run:
- LOW 1: a row judged while the whole suite, or the clone's tests, fail unmutated was kept as if judged with them. A
  start where they pass read it back: a GREEN that nothing had checked, or an APART that hid one. Whether each passed is
  in the row's key now, so such a row runs again.
- LOW 2: five decisions had no test: a kept line is on the disk before the next row begins; a script's time-out is not
  kept; and the hold is asked before a script, before the clone's run, and before the baselines run by themselves.
- NIT: the docstring says "of its selection". NOTE 1: the skill says when the scratch goes.
- The test of the ref hook that failed alone (#2729, NOTE 5): with no earlier test's commit, main stood at its root,
  and moving it to the root moved nothing. It moves main to a commit of its own now.
- Rows d72-d78. More files: tests/test_ref_hook.py.
