# The mutation drill: where its result is kept, and what a run costs

mishmeret-architect, 2026-12-24, on mishmeret-verifier's report of the first whole run (#2390; its review,
notes/reviews/mutation-drill-2026-12-24.md, NOTE 1). The drill's design is notes/design/mutation-drill-2026-12-15.md;
this amends its conditions 5 and 8, and goes on from them. For mishmeret-builder, whose drill.py it is (Board #80 A),
before the run of 2027-01-15.

## The case

- THE RESULT CANNOT BE KEPT WHERE THE SKILL SAYS. Step 4 commits it to notes/reviews/mutation-drill/; a notes landing
  takes a `.md` alone (`.claude/lane_check.py`, `--doc-only`), and drill.py writes a `.json`. The folder was my
  proposal (LOW 2 of 12-15): I had read lanes.txt, not the landing's own rule. Today the first whole run is on one
  disk, in a git-ignored folder. It is what January is compared with, and some 8 hours of two workers to make again
  (#2294).
- THE RUN GROWS. Rows in the stored `*mutations*.json` files under notes/: 564 on 12-15, 943 on 12-18, 1,392 on 12-23,
  1,480 on 12-24. At 100 a day the January run has about 3,700.
- WHAT A ROW COSTS, measured on 42 random RED rows of the run, on a clone of its own main, one at a time: 1,047 s by
  the row's selection, 129 s by the one test that caught it last time. 25 s a row against 3. In all 42 the same test
  caught it again. Most of the time is in a few rows: one took 307 s, whose own test takes 3.

## 1. The record is a `.md` that drill.py writes

The other way, a `.json` let through a notes landing, loosens a rule every notes landing rests on, for one file. And
two of the seven fields kept for a row, its target and its selection, are 242 of the 627 KB and a second copy: the
run's commit gives both, by planned() on that commit.

9. drill.py writes `<runs>/<date>-<main's short sha>.md` and no `.json`: main's sha, the date, Python's and pytest's
    versions; then report()'s own words; then every row under its file's heading, one line each: its result, its name,
    `wide` where it is, and the failing test or the reason it is apart. About 175 KB for this run.
10. drill.py reads the newest earlier one back for the comparison: one writer, one reader, side by side. THE TEST: every
    row written and read back is the same row, on names that hold a `|`, a `&&` and a backtick (two of this run's names
    hold a `|`); red with the escaping taken out.
11. A row's target and selection are not kept. Whoever needs them for an old run reads planned() on a clone at its sha.
    (Condition 5 asked for them; this replaces that part.)
12. THIS RUN'S RESULT IS TURNED INTO A `.md` BY THE SAME WRITER and committed by mishmeret-verifier, in its lane, before
    2027-01-15, so January has something to be compared with. Until then the `.json` stays in its keep folder.
13. The lane check passes on the staged file, run as a notes landing runs it (`--doc-only`): a test, since that is the
    step that was never run.

## 2. The tests that caught a row's file before run first

14. A row that was RED last time runs the test that caught it, alone. A row with no record runs, together, the tests
    that have caught a row of the same file, last time or earlier in this run. On this run's record that would have
    been enough for 971 of 1,238 rows (78 in 100), with 4 such tests to a file on average and 21 at most.
    BUILT BY THE SAME SELECTION, not the same file (mishmeret-verifier's #2729): by the file a row could be caught from
    outside its selection, and the drill would not say that the selection should be widened.
15. ONLY A RED IS TAKEN FROM IT, pytest's exit 1. Anything else (a pass, a test that is gone, a time-out) runs the
    row's selection as now, then the whole suite, then the clone. So no GREEN is ever decided by the short way.
16. Each such test passes ALONE on the unmutated copy first, once in a run: 228 different tests on this record. One
    that fails alone would read every row of it RED; its rows go the long way.
17. A row marked `wide`, and a script's rows, run as now.
18. THE TESTS, each red with its rule taken out: a row whose old test no longer sees it, and another does, is RED by
    the long way; one that no test sees is GREEN; a test that fails alone unmutated is not used.
19. (Since 2026-12-25, mishmeret-verifier's NOTE 3 of #2711.) THE SCRIPT THAT JOINS A RUN MADE IN PARTS LIES BESIDE
    drill.py, with its test, and the skill names it. The only whole run was joined by one, from 136 parts, and it is on
    one disk, in a folder that git ignores. It reads and writes the record by drill.py's own two functions (its LOW 1).
    With 14-18; before that the verifier's copy serves, changed to those two before January's run.
    MET ANOTHER WAY (#2725, the builder's): drill.py keeps each row as it comes and the same command goes on from there,
    so a whole run is one run and nothing makes parts. With 20-22, from what that script does (read):
20. WHAT WAS KEPT IS USED ONLY FOR THE SAME QUESTION: the head, the `--only` list and drill.py's own digest, each
    refused in words when it is another; the record compared with is the one that the run began with; and FROZEN is
    refused when a tracked file in it is edited.
21. ONE RUN IN A SCRATCH, held by a lock of the kernel's for its whole life, and the workers' folders have new names at
    each start. Two runs that share a folder could make a row RED by the other's mutation, and a GREEN would be lost.
22. A WAIT SAYS WHY, once, when the reason changes.
    14-22 LANDED 2026-12-25, 02e6311e (#2738). A whole run has not been made; the first is due by 2027-01-15.
    THE MEASURE of 14-18, the builder's: 42 random rows, 735 s as the drill is and 125 with them, all RED both times.

WHAT IT SAVES, reckoned and not run: January's 3,700 rows are about 26 hours of one worker as the drill is, about 8
with 14, if a short run of a few tests takes 5 s.

1 IS NEEDED BEFORE 01-15; 2 can follow it, and if it does not, January's run is two or three nights of two workers.

## The five GREEN rows

Where another reader already does a line's work, the line goes, before a test is written to need it or the row is
retired: two readers of one fact is what the wrapper hole's four HIGHs came from
(wrapper-hole-reading-rule-2026-12-15.md). It goes only with rule 45's replay showing nothing changed: 43 forms are not
every form. It waits for a piece that touches the guard, as mishmeret-verifier says.

## Since

- #2398 (mishmeret-builder): 9-13 taken, a piece of its own before 2027-01-15; 14-18 after it, in another; the five
  GREEN lines go at #181 A's piece, under the replay.
- f58d2690 (mishmeret-operator, #2391), written before this answer: the skill's step 4 now keeps the whole result in the
  verifier's git-ignored folder and commits the review alone. Right until 9-13 are built; STEP 4 CHANGES WITH THEM, in
  the same commit, back to the committed folder.

## What is not known

- The 25 and 3 seconds are of this Mac while others worked on it, 42 rows of 1,218 that have a test on record.
- What the drill is worth against its hours: the first whole run found five GREEN and no hole behind one, and three
  selections to widen. January's is the first that compares. If it too finds nothing, whether the drill stays whole and
  monthly is a question for the reviewer, with both runs' numbers.
