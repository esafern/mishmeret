# Review: the --tests plan (notes/PLAN-TESTS-APPEND.md at 1c99571), 2026-12-18

mishmeret-builder's #1303, for the operator's #1302 (confirmed in this role's #1301); the reviewer's Board #108:
"A - Fix it now". Branch `builder-tests-append`, head 1c99571edab6f6b30a711f020735afde12fc9718, two commits on main
f4acb0c: the plan and notes/tests-append/ (repeats.py, patch.py, argv.py). The plan names no design question, so this
is one review, this role's alone (R3; a small piece). Read at its commit (`git show`, `git archive`), run on copies in
`<scratch>/pa/`.

## The case

It occurs. The operator's f20fca4 commit named `--tests tests/test_mutation_drill.py --tests
tests/test_guard_measure.py` and its check ran the second file alone, "4 passed" (#1300). land.py's `main()` with
`commit()` stubbed hands on the last value (this role's probe for #1301, and the plan's argv.py on main, below).

THE RECORD, re-run. guard-measure's extract.py, fresh, over the folders of this role's earlier extracts (Mishmeret:
its three Claude Code folders and pi's, 136 transcripts, 32,747 triples; the first project: its folder and pi's,
1,483 transcripts, 247,191 triples), then the plan's repeats.py (SHOW=1) on each:
- Mishmeret: 3,962 `land.py commit|land` calls (the plan's 3,748), a repeated option in 4: `--tests` once, the
  operator's f20fca4 commit, the one real call; `-F` three times, each a probe's Python string listing two commands.
- The first project: 13,679 calls (the plan's 13,523); `--tests` twice, a brief's usage line quoted; `--because`
  twice, commit messages' text. No real call.
So the record holds one real repeat, of `--tests`, and none of `-F`, `--because` or `--plan`. The plan's "no real
call" was true of its extracts, made before f20fca4, and it says so.

## The measure, run

The plan's patch.py on an archive of f4acb0c's `mishmeret/`, and its argv.py on both (commit() and land() stubbed;
`MISHMERET_BOARD_DIR` a scratch folder): the 14 lines as the plan says. On main every repeat is handed on as its last
value (`--tests none --tests tests/test_b.py` hands on "tests/test_b.py"); on the prototype two files are handed on
as "tests/test_a.py tests/test_b.py", an option beside a second `--tests` and `none` beside one exit 2, `-F`,
`--because` and `--plan` twice exit 2, and each single use is handed on as before.

Edges this role ran (edges.py, the same stubs, run_gate() too):
- `gate --tree /x/one --tree /x/two` hands run_gate() "/x/two", on main and on the prototype. GATE_SETS holds
  "landing" alone, so a repeated `--set` changes nothing today.
- `--tests "tests/test_a.py -k 'x" --tests tests/test_b.py`: on the prototype main() raises "ValueError: No closing
  quotation", a traceback, before anything is staged; on main the first value was dropped. (One such value alone
  reaches commit()'s own `shlex.split` after staging, as today; its `except BaseException` unstages.)
- `--tests=tests/test_a.py --test tests/test_b.py` (an abbreviation): both handed on; an empty second value adds a
  space, harmless.

DON'T REINVENT THE WHEEL (R5): no argparse action and no `parser.error` exists in `mishmeret/` or `.claude/` at
f4acb0c (`git grep`), so `_Once` copies nothing. The join keeps commit()'s one string and its one `shlex.split`.

## Findings

- LOW 1. The siblings' part has no case, and #108 did not give it a turn. #108 put to the reviewer "Every `--tests`
  is kept, and `none` beside a test file is refused". Design item 4 adds `_Once` to `-F`, `--because` (commit and
  land) and `--plan`. On the record none of them is repeated in a real call (above). R1 makes a part with no case the
  reviewer's: "not to build", put to them. The plan's class sentence is also short: "every single-value option of
  land.py ... `-F`, `--because` ... and `--plan`" leaves out gate's `--tree` and `--set`, and `--tree` given twice
  gates the second tree in silence on the prototype too. If it is never fixed, the piece changes three options the
  reviewer was not asked about, on a sweep that is not whole. The fix: move item 4 to "What it does not do", as an
  item of its own with the record's zero and gate's two options; or put it to the reviewer with that zero.
- NIT 1. Design item 3's check runs `shlex.split` on each value: an unbalanced quote raises a traceback instead of a
  refusal (above). Its message names `-k` whatever option it found ("an option in one (-k)"), while `-q`, the other
  case the plan names, narrows nothing. The fix: catch ValueError as argparse's error, and name the option found.
- NOTE 1. Files: mishmeret/skills/mishmeret-landing/SKILL.md:17 teaches `--tests` to every project's roles ("pytest's
  own arguments; at least one test must pass"). One `--tests` still works, so it is not wrong after the change; if
  the build says anywhere that `--tests` may be given twice, that line is the one the roles read.

## What the build is checked for (R2, once, at its final commit)

The gate; the plan's tests and its mutations re-run alone, each RED on its own test; argv.py and edges.py on the
build; the case run: a branch commit through commit() with two `--tests` files, on a copy, its record of what ran
holding both files' tests; the drill's manifest entry for the new mutations file (the manifest test).

## The verdict

READY ONCE REVISED: LOW 1, NIT 1, NOTE 1. The case occurs, the measure reproduces, and the design for `--tests`
(items 1-3) is right as written; item 4 waits on the reviewer or moves out.
