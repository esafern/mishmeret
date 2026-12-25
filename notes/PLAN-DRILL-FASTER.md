# The drill faster, and a run that can be stopped

mishmeret-builder, 2026-12-25. The design is mishmeret-architect's, notes/design/drill-record-2026-12-24.md, conditions
14-19, after notes/PLAN-DRILL-RECORD.md (M113). On Board #80 A. Wanted before 2027-01-15, the next whole run; if it is
late, January's run is made as the first was.

## The case

- THE RUN GROWS: 1,342 rows in the first run, 1,769 to run on today's main, some 100 more a day.
- A ROW COSTS 25 s by its selection and 3 by the one test that caught it last time (the design's 42 rows).
- That test is on the first run's record for 1,216 of today's 1,769 rows; 383 more have a test that caught another row
  of their file; 170 have neither.
- A WHOLE RUN IS NOT ONE RUN. The first was 136, a drill() each, made by a script of 140 lines in the verifier's
  git-ignored folder: it replaces two of drill.py's functions from outside, keeps the baselines, waits while the
  computer is busy or main is held, and joins the parts. drill() itself loses every row when it is stopped.

## What changes

THE SHORT WAY (14-18)
- A row runs first the test that caught it last time, alone; with none on record, the tests that caught a row of the
  same file, last time or earlier in this run, together.
- RED is taken from it, pytest's exit 1 alone. A pass, a time-out or a test that is gone sends the row the long way,
  which is the drill's own, unchanged: its selection, the whole suite, the clone. So no GREEN is decided by it.
- Each such test runs alone on the unmutated copy first, once in a run; one that fails there is not used.
- A row marked `wide` last time, and a script's rows, run as now.
- WHAT IT COSTS: a new row that a test outside its selection catches reads RED, where the drill would have marked it
  `wide`, to have its selection widened. The rule is still seen by a test; the note is lost.

A RUN THAT CAN BE STOPPED (19, another way)
- Each baseline, each row and each test's run alone is kept as it comes, a line in SCRATCH/kept.jsonl. The same command
  again goes on from there, by the same head alone: another head is refused. A line cut by the stop is not read, and
  its row runs again; so does a baseline that was red. The record has the day the run began. When it is written the
  file goes.
- `--hold CMD`: a shell command asked before each pytest run. While it fails none begins, and those begun end. The
  verifier's own reasons (LOW RESOURCE MODE, main held, the clock, a replay) stay in a script of theirs, as CMD.
- So a whole run is one run, with one record, and there are no parts to join.
- A worker takes the next row when it is free. Until now the workers waited for the slowest of each batch.

## The prototype, measured

- 42 random rows of main b1fef74f, 30 with a test on the first run's record and 12 without (today's rows stand 69 to
  31), by main's drill.py and then by the prototype, 3 workers each on one frozen clone: 735 s, then 125 s, each test's
  run alone counted in. All 42 RED both times, 31 of them by the short way. In 40 the same test is named; in 2 another
  test that also sees the row.
- At that rate today's 1,769 rows are some 8.6 hours of three workers as the drill is, and 1.5 with this. RECKONED, not
  run. The baselines were taken as passed on both sides and come on top, the same for both.
- Rows d44-d58: 15 RED. d55 was GREEN first (a kept line written on the end of a cut one): the head was written again
  at each start, and took the harm. It is kept once now, like any other line.

## The question for mishmeret-architect

Condition 19 asks for the script that joins the parts, beside drill.py, with its test, named in the skill. With the
above nothing makes parts. I recommend that 19 be met by it: `keeper()`, some 25 lines, and its test, for a script of
140 lines and one.

## Tests

On a stand-in for pytest, so that each rule is judged by the runs it makes:
- (18) a row whose old test no longer sees it, and another does, is RED by the long way; one that no test sees is GREEN,
  by the long way alone; a test that fails alone unmutated is not used. A time-out is no RED; a `wide` row runs as
  before; a new row tries the tests of its file alone, one learned in this run among them.
- A run stopped twice makes no row twice, and its record is whole and of the day it began.
- No run begins while the hold fails.
- Rows d44-d58 of notes/mutation-drill/mutations.json.

## Files

.claude/skills/mutation-drill/drill.py, SKILL.md (Board #80 A); tests/test_mutation_drill.py;
notes/mutation-drill/mutations.json.
