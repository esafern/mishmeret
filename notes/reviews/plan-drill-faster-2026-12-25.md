# The plan of the drill faster, and a run that can be stopped: READY ONCE REVISED

mishmeret-verifier, 2026-12-25. notes/PLAN-DRILL-FASTER.md at e2ac6c4b5487e725a9280bd23a5f3e47959d47a2 (#2726), over main
b1fef74f. Board #80 A. Written before the architect's #2728 was read; its answer is folded in at the end.

**Verdict: READY ONCE REVISED.** Two MEDIUMs, four LOWs, five NOTES. The prototype is not committed, so it was not read
or run (R46): its times and its rows are the builder's.

## The case: it occurs

Counted again on a copy of main b1fef74f by its own planned() and the first run's committed record: 1,769 rows to run,
1,216 of them with their own test on record, all of those tests still collected. The first run was 136 parts, from
12-23 to 12-24, standing aside for other work between them. The arithmetic holds: 735 s and 125 s for 42 rows are 8.6 and
1.5 hours for 1,769.

## Findings

- **MEDIUM 1. SEVENTEEN ROWS ARE NOT RUN ON MAIN TODAY.** notes/demo-showcase's rows are seen by one test, which a copy
  without .git skips; its selection, `-k showcase`, passes no other. Since 1a46949f, mutate.py answers "0 WITH NO TEST
  PASSED" to that, the drill reads it as a red baseline, and all 17 are APART, "its selection fails unmutated" (run:
  passed at a12e79cc, not at 1a46949f, nor on main). If never fixed: January's run ends 1, and no one learns whether
  the showcase's rules are still seen. The other 95 selections that name less than whole files pass; the 33 of whole
  files were not run.
  I LET IT THROUGH: my check of that piece says that the drill runs "where no test is skipped", and I had not run it.
  THE MEND, tried (mend.py): the manifest's selection for that target is `["clone"]`, and such a row runs CLONE's tests
  on a clone, its baseline the clone's own, which is run already; green there, the whole suite, as now. The 17: RED, by
  the showcase's own test, in 54 s by three workers (the whole suite's baseline taken as passed). They are then no longer `wide`, which asks each month for a
  selection that cannot be widened; and each no longer runs the whole suite, 11 minutes, on its way to the clone.
- **MEDIUM 2. A RED BASELINE IS BELIEVED AT ONCE, AND THE RUN GOES ON.** The plan runs it again at the next start alone; a
  run that is not stopped has none, and its kept file goes at the end. If the whole suite's is red under load, no GREEN
  of the run is checked; if a selection's, all its rows are APART. It has happened to the whole suite's (V362, #1560:
  under load, and it passed after). parts.py ran each red one again alone before any row. The mend: that, in drill().
- **LOW 1. A row's EXIT, FAULT or TIMEOUT is kept as if it were its result.** A pytest killed from outside, by whatever
  stops the run, ends by a signal, and verdict() makes that `EXIT -15`; kept, it goes into the record as a finding. The
  mend: at a start, only RED, GREEN and APART are taken from the kept file, as a red baseline is not.
- **LOW 2. The answer to the first question: the short way need lose nothing.** Try the tests that caught a row of the same
  file AND the same selection. Such a test lies in that selection, so a row that it catches is not `wide`. Of the 97 rows
  with a file's test on record, 96 still have one. By the file alone, 33 of them would try a test outside their own.
- **LOW 3. 383 and 170 are not the rule's.** They count rows whose MUTATED file (role_guard.py, say) has a row on record.
  The rule's file is the rows' own: 97 have a test there, and 456 have none until one is learned in the run, the
  first of 20 new files. By the mutated file a set is up to 51 tests. Say which the prototype does.
- **LOW 4. WHERE SCRATCH LIES, and that FROZEN is as committed.** The first run kept its parts apart from its scratch. With
  kept.jsonl in SCRATCH, a scratch in a session's temporary folder is lost to a reboot or a cleaning; and in a
  worktree a copy without .git is, to git, that worktree. The skill names one outside every repository that a reboot
  leaves (`~/Library/Caches/`). And FROZEN now stands for days, compared by its head alone: parts.py also refused one
  with an edited file (`git status --porcelain -uno`).

## The builder's three questions

1. LOW 2.
2. Yes, with MEDIUM 2, LOW 1 and LOW 4, which are what parts.py had besides. Its `again` (each GREEN once more, alone)
   stays the verifier's, by mutate.py. So nothing is left for a script that joins parts: 19 is met without one.
3. It can be left. But mutate.py's limit is the parent's, so a mutant that loops goes on for ever once the drill is
   killed. The skill names the clean stop: make CMD fail, wait for the runs begun to end, then stop the drill.

## NOTES, no change of design

1. When a hold begins, one line: the time, and CMD's output. A CMD with a slip in it fails too, and then waits in silence.
2. Two starts on one SCRATCH would share the workers' folders and the kept file: a lock on the file refuses the second.
3. The plan says which of these is kept: a row's `said` and `wide`; a script entry's rows (else they run at each start).
4. The 1.5 hours hold no GREEN and no `wide` row, and the 42 had none. The first run had 5 GREEN and three rows that the
   whole suite saw; a GREEN runs the whole suite, 11 minutes.
5. Condition 16 has a case on this record. test_ref_hook.py's
   `..._import_no_function_from_the_commands_environment` passes in its file and fails alone (three runs): it needs a
   commit that an earlier test makes. It is the test's fault, for its next touch. The other 44 files' sets of more than
   one test pass together, unmutated.

## The architect's answer (#2728), read after the above

19 is met by the plan, with three conditions more, and I refuse none. 20 holds LOW 4's second half (FROZEN edited is refused),
and refuses another `--only`, drill.py or last record too. 21 is NOTE 2's lock, and gives the workers' folders new names
at each start. 22 is NOTE 1. Two things differ:
- It calls the lost `wide` note a fair cost. LOW 2 keeps the note for one row of 97.
- It asks whether `again` is still wanted: not in the drill (the second question above).
Its question on a script entry's rows is NOTE 3. MEDIUM 1 and 2, LOW 1 to 3 and where SCRATCH lies are in neither text.

## Not run

The prototype; the whole suite; the 33 selections of whole files. Probes in this role's keep, `de/`.
