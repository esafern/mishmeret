# Plan: every --tests run, an option given twice refused (land.py)

## The case

mishmeret-operator's #1302, which mishmeret-verifier confirmed in #1301: `land.py commit ROLE code ... --tests A
--tests B` runs B alone and says nothing. `--tests` is a plain argparse option (mishmeret/land.py:1100), so a
second one replaces the first. The operator's commit f20fca4 named two test files; its check said "4 passed", one file's count. Nothing
lands untested this way: the landing's full gate runs every test. But a branch commit runs fewer tests than it names.
The reviewer, Board #108: "A - Fix it now".

THE SIBLINGS (SWEEP THE SIBLINGS): every single-value option of land.py behaves the same way - `-F` (the message),
`--because` (commit's and land's) and `--plan`. Given twice, the last is kept in silence: a commit's message or the
reviewer's words swapped, a landing's plan changed. notes/tests-append/argv.py runs main() on each, with commit() and
land() stubbed, on main (f4acb0c): every repeat is handed on as its last value, exit 0.

ON THE RECORD (notes/tests-append/repeats.py over guard-measure's extracts, every `land.py commit|land` call):
3,748 calls in Mishmeret and 13,523 in the first project. A repeated option appears in 3 and 4 of them. Each was read:
all are text that names land.py without running it - a probe's string, a brief's usage line quoted, two commit
messages. No real call repeats one. The operator's f20fca4 came after the extracts were made.

## The design

1. `--tests` TAKES `action="append"`: each value is kept, and main() hands commit() the values joined by a space -
   one pytest run, as one `--tests "A B"` is now. commit() is unchanged.
2. `--tests none` BESIDE ANOTHER `--tests` IS REFUSED: "none" says no test can name the change, so it cannot stand
   with a test that does.
3. TWO `--tests` WHERE EITHER HOLDS AN OPTION ARE REFUSED: the values are one pytest run, so a `-k` given with one
   file would narrow the other's tests too - the same silent loss. The files and their options go in one `--tests`.
   `-q` is refused the same way (strict and harmless: one `--tests` takes it).
4. `-F`, `--because` (commit and land) AND `--plan` REFUSE A SECOND VALUE: `_Once`, an argparse action that calls
   `parser.error` when its value is already set. Each refusal exits 2 with argparse's usage line, before anything is
   staged.

THE PROTOTYPE (notes/tests-append/patch.py on a scratch copy of f4acb0c; argv.py, 14 argv): two files handed on as
`tests/test_a.py tests/test_b.py`; `-k x` with one of two refused; one `--tests` holding two files and `-k x` handed
on whole; `none` with a file, and `none` twice, refused; `-F`, `--because` and `--plan` twice each refused, exit 2; one
of each handed on as before. On main, the same 14: every repeat handed on as its last value.

## Files

mishmeret/land.py (`_Once`, main's parser and its two checks, the usage line at :12); tests/test_guard.py (the land
tests' home); docs/REFERENCE.md (the `--tests` paragraph, :279); notes/tests-append/ (repeats.py, patch.py,
argv.py); a mutations file and the drill's manifest entry.

## Tests

- main() with commit() and land() stubbed, as argv.py does: two `--tests` handed on joined; `none` with a file
  refused; an option in one of two refused; one `--tests` with files and `-k` handed on whole; `-F`, commit's
  `--because`, land's `--plan` and `--because` given twice each refused with exit 2, nothing handed on.
- A branch commit through commit() itself with two `--tests` files: the record of what ran holds both files' tests.
- Each rule red with it taken out (guard-measure's mutate.py): `append` back to a plain option, each check, `_Once`.

## What it does not do

- The other scripts' single-value options (board.py, check.py, setup_project.py) still keep the last in silence.
  None of them claims a count of tests run, so they are left out. The sweep would be an item of its own.
- Two `--tests` with their own options (one file with `-k x`, another whole) cannot be said: they are one pytest run.
  Run two commits, or name the tests by node id.
