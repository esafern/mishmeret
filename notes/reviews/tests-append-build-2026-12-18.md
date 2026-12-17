# Check: the --tests build (`builder-tests-append` 0c24b06), 2026-12-18

mishmeret-builder's #1307: the build of notes/PLAN-TESTS-APPEND.md, revised at 6d11631 on this role's #1304
(notes/reviews/tests-append-2026-12-18.md). Branch head 0c24b0699b035af14cd7254d19f881f21a13a5f7, four commits on
main f4acb0c (the plan's three and the build). Checked once, at that head, on copies in `<scratch>/tb/` (each a `git
clone -s` at the head): `gate/`, `mut/` (the mutations), `case/` (argv.py, edges.py, the case).

## The case, run

The operator's f20fca4 named `--tests tests/test_mutation_drill.py --tests tests/test_guard_measure.py` and ran the
second alone. The build's test_land_commit_with_two_tests_files_runs_both is that commit's shape: a branch commit
through `main()` with two `--tests` files, pytest run by `run_pytest` with its record (the lane check stubbed alone).
- On the build: passed (with the other new test, "2 passed").
- On `case/` with mishmeret/land.py put back to f4acb0c's: it fails, "assert (['test_two.py::test_two'] ==
  ['test_one.py...py::test_two']": the second file alone ran, the defect as f20fca4 met it.

## The checks

THE SUITE: `land.py gate --tree <scratch>/tb/gate` gave "exit 0: 423 passed, 3 warnings in 341.85s", rc 0 (421 at
f20fca4's check, and the two new tests).

THE MUTATIONS, the builder's notes/tests-append/mutations.json re-run (`mutate.py ... -- tests/test_guard.py -k
"runs_every_tests_given or two_tests_files_runs_both" -q -x`, the config's python): "BASELINE passed", 6 rows, 6
RED. Each failing line read (R35); each is in
test_land_commit_runs_every_tests_given_or_refuses_what_one_run_cannot_say, at the assertion its rule guards:
- t1 (`--tests` a plain option): "AssertionError: ['tests/test_a.py']", the first case's own `given` - a plain
  value joined by `" ".join` breaks the single file.
- t2 (the last value alone): "AssertionError: ['tests/test_a.py', 'tests/test_b.py']", the two-file case.
- t3 (`none` let through), t4 (an option let through): "Failed: DID NOT RAISE SystemExit".
- t5 (the quote's error not caught): "ValueError: No closing quotation", the traceback NIT 1 named.
- t6 (the checks on one `--tests` too): "SystemExit: 2", the one `--tests` holding files and `-k`.
The case test is in no row's first failure (each row stops at the first test, `-x`); it is shown red above, on
main's land.py.

THE MEASURE: the plan's argv.py (15 argv) on the build gives the plan's lines: two files joined; `-k` and `-q`
beside a second refused, each named ("so -k in one applies to them all"); an unclosed quote "--tests: No closing
quotation", exit 2; `none` beside one refused; `-F`, `--because` and `--plan` twice handed on as their last value,
as on main (out of the piece). This role's edges.py: `gate --tree` twice hands on the second, as on main (out of the
piece, in "What it does not do"); `--tests=A --test B` both handed on.

THE WORDS: land.py's usage line and docstring, docs/REFERENCE.md:282 and the landing skill's step 1
(mishmeret/skills/mishmeret-landing/SKILL.md:17) say the same: more than one `--tests`, one run; `none`, an option
or an unclosed quote beside a second refused. No added line over 120.

## The parts (R64)

The plan's Files, each in the diff: mishmeret/land.py (the parser, the checks, the usage line), tests/test_guard.py
(two tests), docs/REFERENCE.md, mishmeret/skills/mishmeret-landing/SKILL.md, notes/tests-append/ (repeats.py,
patch.py, argv.py, mutations.json), the drill's manifest entry (the manifest test is in the gate). Design items 1-3
are in land.py's `main()`. Item 4 left the piece on #1304's LOW 1: owed by record, the plan's "What it does not do"
(land.py's other single-value options, gate's two among them, asked of the reviewer when its turn comes).

Read, not a finding: one `--tests` alone with an unclosed quote still reaches commit()'s `shlex.split` after the
names are staged, as on main; its `except BaseException` unstages them. The plan's checks are for two or more.

## The verdict

READY TO LAND, no findings. Net code lines: mishmeret/land.py +16 (21 added, 5 removed: the checks 14 with their
2-line comment, the parser's line 3 for 2, the usage line and docstring 3 for 2, the call 1 for 1); tests +49. The
search of R5 tried commit()'s one tests string and its one `shlex.split` (kept: the join feeds it), argparse's own
`append` and `error` (used, not written by hand), and any repeat check already in the code (none, `git grep` at
f4acb0c, #1304). None is reinvented.
