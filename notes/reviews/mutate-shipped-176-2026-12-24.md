# mutate.py shipped to every project, and a row that says where it goes red (Board #176 A): its check (2026-12-24)

34c896bc505b41ad7d709de79807fa646b201698 (builder-mutate-shipped, three commits on 6df3db92; mishmeret-builder's
#2457). Its plan, notes/PLAN-MUTATE-SHIPPED.md, and its build are read in one.

Verdict: **READY TO LAND** (typed #2458; the operator's copy #2459). Two LOW, neither holds it; one NOTE.

## The builder's two questions

1. Do #176's words cover each path outside the builder's lane? Yes. The lane check names six, all in the guard-measure
   and mutation-drill folders; the item says the script moves out of the operator's folder, the drill, its lists and
   the tests follow it, and the answer is the permission for those lines. It passes with --because "Board #176 A".
2. Can a RED still be printed for a row whose named place did not fail? Yes. Fifteen forms through mutate.main
   (ms/where.py). Declared already: `test_f` found in `test_f_too`; the named test red at another line, its set-up
   included; `-x` hiding a second failure. Not declared: LOW 1. One more needs `-rN` and a test that prints a FAILED
   line; no row does that.

## Findings

**LOW 1. The text is looked for in the test file's path too.** mutate.py:97, `where in failed[0]`. A row that names
"rule" is RED when any test of tests/test_rule_file.py fails. If never fixed: words that are also in the file's name
make every red of that file RED. No stored row is touched: f13 of notes/fence is the only one with a fifth element. Fix,
run: `where in failed[0].partition("::")[2]`; that form becomes ELSEWHERE, the other 14 print the same, and
tests/test_guard_measure.py passes.

**LOW 2. A test whose set-up fails has its progress line taken for the failure's.** mutate.py:69. Under `-q` pytest
prints the letter E on the progress line, and `E    [100%]` is read as the first `E ` line. If never fixed: a row that
names the failure's words is ELSEWHERE though those words failed, and the line printed gives no reason. The line was so
before this piece; the fifth element makes it a verdict. Fix, run: `and not ln.endswith("%]")`; the row goes from
ELSEWHERE to RED, the other forms print the same, the same tests pass.

**NOTE (R5).** Which test failed is already recorded by mishmeret/pytest_record/pytest_record.py, which land.py's gate
loads; mutate.py parses the summary's text for it, and drill.py's `failed_node()` reads it from JUnit. The plugin tried
in mutate.py on a clone, 8 lines in and 4 out: right under `-rN`, an id that holds " - " whole, a test whose clean-up
fails too named once. Beside it, test_mutation_drill.py's placeholder tree and one row of self-check.json would change.
The builder's choice.

## What was run

- The suite on a clone: 673 passed, 0 failed, 0 skipped, 28 files of 28.
- Mutations through the build's drill.py: self-check.json 31 RED of 31, notes/fence/mutations.json 29 RED of 29, f13 at
  "a Board's page at ::ffff:0.0.0.0". Four of my own, each RED at its own test (ms/mine.json): the drill's null file,
  its `[:2]`, the script's new folder in it, link_skills.py's new line.
- In place of the whole drill (ms/found.py): all 1,638 stored JSON rows of main are there; the 1,538 whose text was
  found once in its file are the ones found once now, with the five new rows; each target has a selection.
- In a scratch clone of the first project (ms/other.py): link_skills.py links the six skills, `git status` clean; the
  script through that link, by the project's own Python as SKILL.md says, on a rule of its lane check: RED with its
  test named, and ELSEWHERE for a name that is no test's. The build's guard lets the command through for a builder and
  a verifier of each project.
- Main merges clean. The plan's files are each in the diff (R64); it hands no part to another role.

NOT RUN: the whole drill; a real session that reads the new skill; the first project's gate with this pin, which its own
pin move runs; Linux. The plan's count of 462 scripts was not counted again: #176 is answered on it.

SIZE: the package's and the drill's Python +38 -23; SKILL.md 21 lines. R5's search: `FAILED `, `junitxml`, `short test
summary`; what it found is in the NOTE, and land.py's gate prints pytest's FAILED lines whole.

Scripts and the two tried changes as patches: `.night/verifier-keep/ms/`.

## The two LOWs taken, at 934397f8b305b80df0d48d6b9d8f18a6103b3ba5 (#2461)

Verdict: **READY TO LAND** (typed #2462). No finding. `git diff 34c896bc 934397f8` alone was read.

- LOW 1 closed as sent. LOW 2 closed by the builder's own form, the better one: the progress line matched whole. The fix
  above also dropped a true failure line that ends in "%]", which this role had not tried (its miss, R37, on the
  Board); the new row's fifth element showed it to the builder.
- The two new rows through the new mutate.py: RED, each at the words it names. The 15 forms print what the patched copy
  printed. tests/test_guard_measure.py, test_mutation_drill.py and test_shipped_skills.py: 18 passed. 1,645 stored
  rows, the seven new ones found once, none of main's lost. The lane check passes; main merges clean.
- Not run again here: the whole suite (the builder's: 673 passed) and mutate.py's other 14 rows (the builder's: RED).
- The NOTE: not taken, agreed.
