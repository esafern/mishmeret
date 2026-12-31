# A new project from the README: the build's check (#3138)

mishmeret-verifier, 2026-12-31. builder-readme-project at 4cd575e06e7bc22e112b553211f4058bde364956, two commits on main 37e597c8 (Board #232 A, the third fix; the full audit's 4b-M4 = 4d-M1). The
plan as revised on main, f186ac06; its review is readme-project-plan-2026-12-31.md.

## The case, run

- THE README'S FOUR BLOCKS, PASTED AS THEY STAND, line breaks in them too, in a new folder with a HOME of its own, outside a fence; each role's call judged first by every hook that the toy's
  settings.json names. The setup, its printed steps, the Board's page served by the printed line and naming both roles, the commit, the refusal with no verdict, the verdict, the landing: main moved.
  A change whose test fails: refused, main where it was.
- THE AUDIT'S OWN PATH, the parts put in by hand and setup run again: its printed steps alone lead to a landed change. At main's head the same path ends with no land.py.

## The table

The plan's review holds the rows for a new project; each was run again at this commit with the same answer, but for its findings:

| form | at the prototype | at the build |
|---|---|---|
| the parts by hand, no option | the printed commit left the config out | a landed change |
| the guard alone, or with the sessions, then `--landing`, the operator alone named; what it prints pasted | the other roles gone | a landed change, each |
| a Board and no landing, one role with no corner by choice | the same | `land`, `python` and the builder's `kind` printed, no corner; a landed change |
| a landing and no Board | not run | the Board's fields and colors printed; a landed change |
| a `python` and a builder's kind of its own | not run | both kept; a landed change |
| no `.venv` at the setup | "No module named pytest", for good | land.py says to make it |
| writer, then builder | the writer given the builder's section | the builder |
| a kept config that the pin refuses, `--landing` | not run | said, nothing printed to paste |
| a mistyped role or ref over a kept config | refused, as on main | not refused: LOW 1 |

THE TWO REAL PROJECTS, dry, from copies: with no option and with `--sessions`, word for word what main's setup says, but for the pin. With `--landing` norm is shown `land`, `python` and its
builder's `kind`, its Board untouched; the first project, which has both parts, is shown nothing to paste.

## What was asked

1. The second test is MEDIUM 1, MEDIUM 2 and LOW 1 as they were met, and three more forms beside them: a shim in `tools/`, a lane check of its own, a Board with no landing.
2. The narrower judgment: LOW 1.
3. The README, as a stranger: pasted, above. The paragraph that a person starts each role is right, and the guard's refusal says the same.
4. REFERENCE's paragraph and TUTORIAL's lines, read against the code: true.

MEDIUM 2's shape is better than the one tried at the review: that one asked a corner of a role that has none by choice.

## Findings

- LOW 1, `main`: over a kept config, no argument is judged any more. On main `--role "the builder=../b3"` and `--protect "v*"` are refused, the second with the right form, "a ref's full name,
  `refs/...`". At the build the first writes `.claude/agents/the builder.md` and prints a `git worktree add` that makes a branch named `the`; the second writes the ref hook and prints its install, and says
  nothing of the ref. If never fixed: a slip at a pin move leaves a file, and a branch, for a role that is none, and somebody thinks a tag protected. Only `--verifier` needed the change, since its role may be
  the kept config's alone. The mend, run on a copy: `if rel == ".mishmeret/config.json" and not (a.verifier and os.path.exists(kept)):`; the three forms refused as on main, and setup's 10 tests
  green, the new one's `--verifier checker` among them. It leaves one run unjudged, `--verifier` with such a slip beside it. Row r21's text changes with it.
- NIT 1, the tests: four of my rows are green over setup's 10 tests, and each changes what setup writes (below). If never fixed: a later edit breaks a project of that shape with every test green.
  Two of the four are a project that keeps the shim's helper in `.mishmeret/`, as the first project does, where setup must put land.py beside it and the Board's shims must look for it.

Neither holds the landing: a new project meets neither, and an existing one meets LOW 1 only by a slip in what is typed.

## The runs

- THE SUITE, a copy at 4cd575e0, outside a fence, four parts: 942 collected, 942 passed, none skipped. The real place of the landing's copies was not made.
- THE BUILDER'S 21 ROWS, by mutate.py on copies, their baseline green: 21 RED, each by its own assertion.
- MINE, 8, over the whole of tests/test_setup_project.py: 3 RED (a second builder's kind, the Board's hook added at each run, an untracked config joined), 5 GREEN. The five on the product:

| row | the product |
|---|---|
| z1 a shim though the pin has no such module | a land.py written for a pin that has none |
| z3 a kind of its own written over | an architect's kind printed as builder |
| z7 the Board's shims look in `.claude/` alone | helper in `.mishmeret/`: board.py ends in ModuleNotFoundError |
| z8 land.py not put beside its helper | helper in `.mishmeret/`: land.py ends in ModuleNotFoundError |
| z4 the hook after each tool without its matcher | no effect: setup itself reads an entry with no matcher as every tool |

At the build, unmutated, each of the four does what it should.

## The plan's parts (R64)

- What to build, 1: the config's parts, the four shims and the hook, the lane check, the Board's step - setup_project.py, `add_landing`, `landing_parts`, `main`. In the build.
- 2: the files with no option, a shim kept elsewhere, the config in the printed `git add`, the part printed for a kept config - in the build, `main`.
- 3: README.md - in the build. REFERENCE.md, TUTORIAL.md, the two tests, the rows and their line in the drill's manifest - in the build.
- "Not in it": 4d-M2, 4d-M3, #107, #1802 and 4d's other LOWs stay where the plan leaves them.

## Size, and what exists already

setup_project.py +104 -11, net 93; its tests net 195; the whole change +388 -27. Searched for: a port from a name (`crc32`: none other), the landing's part of a config (`"gate_sets"`: demo.py's
own lines, the plan's review's NOTE 1, no change asked), a changed file's name from git (`ls-files`: role_guard.py's alone, another question).

## Not run

Linux; a session of a model that follows the README (the plan's review, NOTE 3: the operator has it for the reviewer); setup with `--write` on either real project; a first landing of theirs.

## Verdict

READY TO LAND at 4cd575e06e7bc22e112b553211f4058bde364956. LOW 1 and NIT 1 are owed with the builder's next change to setup_project.py, best before a project moves its pin, which is when LOW 1
is met.

## The round (#3143)

Landed first: 298605c2, by patch id the build above. The round: builder-setup-slip at 7efac0421f86628161ace2e3c0b7d503f1ed7c2e, two commits on it.

- LOW 1, FIXED, by a better line than the one tried here: the config that setup would write is judged at every run, with the operator in the verifier's place where a config is kept. So a slip beside
  `--verifier`, which this review's line left unjudged, is refused too.
- THE TABLE, its rows from setup's own `--help`: 28 forms of its arguments (5 with nothing wrong in them, the rest slips, or names out of the ordinary, in each option that takes a value but
  `--verifier`), dry, on a new project and on three kept configs (the guard alone; with the sessions; with the Board and the landing too).
  - With no `--landing`, with and without `--sessions`: 224 runs on main 37e597c8, before `--landing`, and on the round. The same answer in each. So no run that main refused now passes.
  - On the round, the same with `--landing`, alone, with a verifier that is a role, with one that is none, and with `--sessions`: 448 runs. No form refused without `--landing` passes with it.
  - Let through, as the builder says: over a config that has both parts, `--verifier` with a name that is no role. Nothing is written from it.
- NIT 1, FIXED: the four rows are the builder's r23 to r26, each RED by its own test.
- THE SUITE, a copy at 7efac042, outside a fence, four parts: 943 collected, 943 passed, none skipped.
- THE 26 ROWS: RED, each by its own assertion. r20 read ELSEWHERE in my run, which gave README.md's row the script's selection; by the manifest's own it is RED.
- AGAIN AT THIS COMMIT: README's blocks pasted, and four of the kept configs' walks, each to a landed change; the two real projects dry, word for word main's but for the pin.

Findings, neither holding the landing:
- NIT 1, a test: no test gives `--verifier` to a new project. Two rows of mine are GREEN over setup's 11 tests: the kept config's exception given to a new one (the product then writes `nobody` as the
  verifier), and the operator's name written in place of the role named. At the round both are right. If never fixed: a later edit writes a project whose landings wait on a role that is none, or
  on the wrong one, with every test green.
- NIT 2: one of the two lost spaces is still lost, in the same line: tests/test_setup_project.py:148, `"-q","--cached"`.

NOTE, no change asked while #232's freeze holds: these are taken in all four states, on main 37e597c8 as on the round: a role given twice, the operator given as a role, a role whose worktree is the
main clone or another role's, a role named `..`, an empty `--foreign` or `--project`. With `--landing` or `--sessions` the first two are refused, and with `--sessions` the empty project.

Size: setup_project.py +5 -2, net 3; tests net 21. No helper to use was found missing: the line calls `refused`, as before. Not run: Linux; setup with `--write` on either real project.

READY TO LAND at 7efac0421f86628161ace2e3c0b7d503f1ed7c2e.
