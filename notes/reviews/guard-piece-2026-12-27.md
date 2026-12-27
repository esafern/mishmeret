# The guard piece of the audit (Board #214 A), plan and build in one

mishmeret-verifier, 2026-12-27. `notes/PLAN-TREES-AND-NAMES.md` and its build, on `builder-guard-piece`, over the piece
that refuses a file in a pin (`open-pin-build-2026-12-27.md`), which lands first. What passes today is on the Board alone
(#2157) until the projects' pins have moved, so this file names no form.

VERDICT: READY TO LAND at a89163d3 (#2910), after one round (NOT YET at c9977ec3, #2904).

## Does the case occur?

A guard gap's reach is its case (R1). Each of the plan's three was run on a scratch repository and reaches main or a
protected ref. On the record, one command of a role in another project had merged in two of our trees (#2903).

## The first check, at c9977ec3: NOT YET (#2904)

- MEDIUM 1, a regression: a kind of folder that main's guard reads was let through. A mend of one line was run first.
- LOW 1: one part of a ref's name was still compared as written, by the guard and by the ref hook. A mend was run first.
- LOW 2: a loop round a command that a shell or a wrapper runs. No mend was run.
- NOTE 1: the plan's "Not built" named one kind of word that cannot be read, and there are more.
- NOTE 2: the time grows with the folders named; past the deadline it refuses.

## The round, at a89163d3 (#2906)

- MEDIUM 1 and LOW 1: mended. LOW 2: built for the git rules, the write rules named as not built. NOTE 1: the plan says
  that there are more and where they are listed.
- No row that main's guard refuses is let through, in any of the tables below.
- The installed ref hook, in the build's own live project: no form of LOW 1 moves a protected ref.

## The table (R65's trial), its rows from the manuals and pi's code

| part | rows | do harm | let through: main's guard | c9977ec3 | a89163d3 |
|---|---|---|---|---|---|
| 1, folders (man bash, zshmisc, git, env) | 191 | 176 | 154 | 72 | 67 |
| 2, pi's paths (pi 1.12.0's own resolver, the URL standard) | 74 | - | 34 | 4 | 4 |
| 3, refs (git's verbs, check-ref-format, the volume's folding) | 99 | 58 | 47 | 15 | 12 |

- Part 1's truth is bash 3.2, bash 5.3 and zsh, each run. Of the 15 rows that do no harm, a89163d3 refuses 3, main 1.
- Part 2 counts a path judged as another than the one pi opens. The 4 are reads, named in the plan.
- Part 3's 12: 5 stop at the ref hook or at git itself, 7 are main's own gap and not this piece's. Of its 41 rows that
  change nothing, a89163d3 refuses 15: each aims at a protected name, and git refuses 12 of them. Its 22 rows of paths: 17 do
  harm, main's guard lets 8 through, a89163d3 7, which main lets through in any spelling.
- The round's own forms: 33 that do harm, main's guard lets 22 through, a89163d3 4; 17 that do none, main refuses 3,
  a89163d3 1, the same as main's.
- The table says what was asked. It does not say that the gap is closed: 67 rows pass, each kind named on the Board.

## The plan's parts (R64)

Items 1 to 7: in the build. README's Limits and docs/REFERENCE.md: owed, after the pins have moved. The ref hook
installed again after each pin's move: owed; by the hand where one runs (ours), else by the project's operator. #2904 and
#2910 gave it to every operator, and were corrected.

## Run

- The whole suite at a89163d3, in three parts outside a fence: 859 collected, 859 passed.
- The 36 rows by mutate.py: 36 RED, each in the test its rule is checked in; the drill's re-pointed m3: RED.
- Rule 45, the builder's two picks together, 55,161 recorded commands, main ecd2db84 against a89163d3: 1 newly refused, the
  case itself; 0 newly let through; 0 faults.
- The lane check fails on the drill's two files alone (Board #80 A). A merge with main is clean.
- The time as the hook runs it, old and new: our two long scripts 5.3 and 6.1 s, 5.5 and 5.7 s; a short command 0.5 s.
- Net product lines: 68 (role_guard.py 66, pi_guard.ts 2, ref_hook.py 0).
- NIT: the plan's Files does not name `mishmeret/ref_hook.py`, which the round changed.
- R5: `_folders` and the round use the list reader that the write rules had, `_loop_words`; no second reader was made.
