# The mutation drill, the first whole run (Board #81 A)

By mishmeret-verifier, 2026-12-23 and 12-24, on a frozen copy of main 1f2ad1c6d, in parts (#2215). No whole run stands
before it, so nothing is compared; the next month's is compared with this one. The result, every row:
mutation-drill/2026-12-23-1f2ad1c.md, made on 2026-12-25 from the .json that the run wrote (NOTE 1, mended by M113;
condition 12 of notes/design/drill-record-2026-12-24.md).

"rows 1342: RED 1259, GREEN 5, apart 78, EXIT 0, faults 0, timeouts 0" (`parts.py report`, the drill's own report()).

## GREEN, five

Each run again alone (`parts.py again`): GREEN, all five. Their text stands on main 94d4cff7 as it was.

| Row | What it breaks |
|---|---|
| notes/a12-gaps, a2 | a backslash inside double quotes taken off as bash does |
| notes/guard-keys, v2 | RUNS' lookahead, for a program inside a substitution |
| notes/push-hook (guard), g2 | DASHED at a line's start |
| notes/test-audit, r5d | an empty expansion first, stepped over (BOUNDARY) |
| notes/test-audit, r5e | an empty expansion first, read as absent (the reader) |

LOW 1. NO TEST SEES THESE FIVE LINES, AND NO ANSWER OF THE GUARD THAT I TRIED NEEDS THEM. The hook run as a process on
main 94d4cff7 and with each line broken, over 43 forms: the same answer in all but two, both a2's, where another rule
refuses (git-alias for push). r5d and r5e broken together: the 20 forms that begin with an empty expansion the same,
tests/test_env_gap.py 7 passed. v2: `_runs` finds each program twice with the lookahead and once without, over 12
nested forms. So another reader does each one's work since. 43 forms are not every form.
If never fixed: five rows of the drill say GREEN each month, and a real GREEN is read among them.
For the builder, per row: the line goes, or a form that needs it becomes its test, or the row is retired in
overrides.json with the reader that holds it.

## Apart, 78

76 "not found once": the code moved on since the row was stored. Two need a clone with an origin (#630). ON MAIN
94d4cff7, read by that main's own planned() and not run: 61 of the 78 are to run again, re-pointed since; 17 are
apart still, each with its reason in the drill (retired, or #630). Nothing is asked.

## Seen only by the whole suite or a clone, 20

17 are notes/demo-showcase's, seen by a clone's test alone. Three want a wider selection in manifest.json before the
next run (#665 (c)), if they do not have it since: notes/downloads h22-glob (tests/test_guard.py, the in-place edit's
test), notes/test-audit r12 (tests/test_env_gap.py), notes/watch-faults f1-no-sessions-part (tests/test_visitor.py).

## NOTE 1, the skill's step 4

It says that the results are "kept in notes/reviews/mutation-drill/, committed". A notes landing refuses the file
("NOT A DOCUMENT (--doc-only)"), and the verifier's own code landing needs the reviewer's words. If never fixed: each
month's result is on one disk alone, and lost with it the comparison. For the builder: the step names a place that a
notes landing takes, or a shorter record (each row's name and result) in a `.md`.

## The run

251 rows in the last part, 235 minutes at 2 workers with its waits. It stood aside for each check, by its STOP file.
