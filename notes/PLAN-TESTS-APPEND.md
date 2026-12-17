# Plan: every --tests run, an option given twice refused (land.py)

## The case

mishmeret-operator's #1302, which mishmeret-verifier confirmed in #1301: `land.py commit ROLE code ... --tests A
--tests B` runs B alone and says nothing. `--tests` is a plain argparse option (mishmeret/land.py:1100), so a
second one replaces the first. The operator's commit f20fca4 named two test files; its check said "4 passed", one
file's count. Nothing lands untested this way: the landing's full gate runs every test. But a branch commit runs
fewer tests than it names.
The reviewer, Board #108: "A - Fix it now".

THE SIBLINGS: every other single-value option of land.py behaves the same way - `-F` (the message), `--because`
(commit's and land's), `--plan`, and gate's `--tree` and `--set` (the verifier's edges.py). Given twice, the last is
kept in silence. notes/tests-append/argv.py runs main() on the first four, with commit() and land() stubbed, on main
(f4acb0c): every repeat is handed on as its last value, exit 0. None is repeated in a real call on the record (below),
and the reviewer's #108 gave this piece `--tests` alone, so they are an item of their own (What it does not do).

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
   The refusal names the option it found; `-q`, which narrows nothing, is refused the same way (strict and harmless:
   one `--tests` takes it). A value shlex cannot split (an unclosed quote) is argparse's error too, not a traceback
   (the verifier's NIT 1). Each refusal exits 2 with argparse's usage line, before anything is staged.

THE PROTOTYPE (notes/tests-append/patch.py on a scratch copy of f4acb0c; argv.py, 15 argv): two files handed on as
`tests/test_a.py tests/test_b.py`; `-k x` with one of two refused, naming `-k`; `-q` likewise; one `--tests` holding
two files and `-k x` handed on whole; an unclosed quote in one of two refused "--tests: No closing quotation"; `none`
with a file, and `none` twice, refused; `-F`, `--because` and `--plan` given twice handed on as their last value, as on
main (out of the piece). On main, every repeat handed on as its last value.

## Files

mishmeret/land.py (main's parser and its checks, the usage line at :12); tests/test_guard.py (the land tests' home);
docs/REFERENCE.md (the `--tests` paragraph, :279); mishmeret/skills/mishmeret-landing/SKILL.md:17, the line every
project's roles read about `--tests` (the verifier's NOTE 1: more than one, one run); notes/tests-append/ (repeats.py,
patch.py, argv.py); a mutations file and the drill's manifest entry.

## Tests

- main() with commit() stubbed, as argv.py does: two `--tests` handed on joined; `none` with a file refused; an
  option in one of two refused, the option named; an unclosed quote refused with exit 2, no traceback; one `--tests`
  with files and `-k` handed on whole.
- A branch commit through commit() itself with two `--tests` files: the record of what ran holds both files' tests.
- Each rule red with it taken out (guard-measure's mutate.py): `append` back to a plain option, each check.

## What it does not do

- LAND.PY'S OTHER SINGLE-VALUE OPTIONS (the verifier's LOW 1): `-F`, `--because` (commit and land), `--plan`, and
  gate's `--tree` and `--set` still keep the last value in silence. None is repeated in a real call on the record
  (repeats.py: 0 real of 3,748 and 13,523; edges.py, the verifier's, for gate). An item of its own, asked of the
  reviewer with that zero when its turn comes.
- The other scripts' single-value options (board.py, check.py, setup_project.py) likewise; none claims a count of
  tests run.
- Two `--tests` with their own options (one file with `-k x`, another whole) cannot be said: they are one pytest run.
  Run two commits, or name the tests by node id.

## The review

mishmeret-verifier's #1304 on 1c99571: READY ONCE REVISED (notes/reviews/tests-append-2026-12-18.md) - LOW 1, NIT 1,
NOTE 1; design items 1-3 right as written; the record re-run on fresh extracts (Mishmeret 3,962 calls, 4 hits: the
operator's f20fca4, the one real call, and three probe strings; the first project 13,679 calls, 4 hits, all text).
Each taken: LOW 1 - item 4 (`_Once`) out of the piece, into What it does not do with the record's zero and gate's two
options; NIT 1 in design 3 and Tests (an unclosed quote argparse's error; the option named); NOTE 1 in Files (the
landing skill's line).
