# Plan: the gate before the merge, on a copy that no one edits (Board #182 A)

The reviewer, 2026-12-24, on "When should the tests before a landing run on a copy that no one edits?": "A", after the
background roles' next round. That landed (902d35f5), and #181 A after it.

## The case

- The first project's audit of 2026-11-16, finding 2: the gate before the merge runs pytest in the role's own worktree,
  and each test reads its files when it is reached. An edit made meanwhile is read by the tests that come later, so a
  pass can be of a mix that no commit holds. The audit counted 9 such edits in four days, each caught by the builder.
- The gate is long: 11 minutes here on 2026-12-24 (#181's landing), and the role waits it out or edits.
- What covers it today: the gate after the merge, on a frozen copy (notes/PLAN-FROZEN-GATE.md). It finds a wrong pass
  once the code is on main.

## The design

`_gate_beside_main` runs the branch's gate in `<copy>/branch`, the worktree taken whole, in place of the worktree.

1. NOT A CLONE, which main's side has: a clone lacks what git ignores. Of the first project's recorded gates, 136 of 136
   in a clone of main's tip skipped 6 tests; 478 of 478 in the whole copy after a merge skipped none, nor did 1,720 of
   the 1,725 run in any other folder, the worktrees among them (counted by distinct result line in the transcripts).
   On a clone those 6 would no longer run before the merge, and nothing would say so: main's side, a clone too, skips
   the same ones.
2. A REPOSITORY OF ITS OWN: a worktree's `.git` is a file that leads to its own index and HEAD. In the copy it gives way
   to a clone's, at the branch's head, so git run by a test there does not reach the worktree's index, and a commit made
   in the worktree does not move the copy's HEAD.
3. THE COPY IS THE HEAD'S: a tracked file of the copy that differs from HEAD was edited since `land` found the worktree
   clean, and the landing is refused, the file named. A file git ignores, or an untracked one, is not compared: it is
   copied as it stands, as the tests read it today.
4. A LINK THAT LEAVES THE WORKTREE by a relative path (`../<the main clone>/...`) is made absolute in the copy: two of
   the first project's worktrees have 15 and 16 of them, to the data git ignores. The others are absolute already.
5. `_whole`, one function for both frozen copies: cp past a file gone meanwhile, and the files marked as just read.

WHAT A ROLE MAY DO MEANWHILE: edit its files. Not commit: the merge is of the head that was gated, and `_merge` refuses
where HEAD moved, as today.

NOT TAKEN: the audit's own fix, a guard that refuses edits while a gate runs. It stops the role's work for the length of
each landing, and holds only what the guard sees.

NOT IN IT: the tests of `land.py commit --tests` and the names before the hold, both in the worktree, both short; the
operator's gate at a code commit in the main tree; a whole suite that a role runs by hand.

## Files

- mishmeret/land.py (`_gate_beside_main`, `_branch_copy`, `_whole`, `_frozen_gate`), tests/test_guard.py
- docs/REFERENCE.md, mishmeret/skills/mishmeret-landing/SKILL.md
- notes/gate-copy/mutations.json (new); notes/frozen-copy/mutations.json and notes/land-dates/mutations.json, a row each
  aimed at `_whole`; .claude/skills/mutation-drill/manifest.json (Board #80 A)
- notes/PLAN-182.md, notes/LOG.md, notes/STATE-mishmeret-builder.md

## The measure

- The copy, timed on real worktrees, read only: 0.6 s of Mishmeret's (1,663 files), 3.3 and 4.1 s of two of the first
  project's (about 10,000 files), no link broken in either. The builder's own, with this change not yet committed, was
  refused in 0.4 s, its two files named.
- The disk: `cp -c` shares the blocks; a copy takes space only for what a test writes.
- Its cost: a red gate leaves pytest's record of the failed tests in the copy, which is removed, so `--lf` in the
  worktree does not know them; the output names them.
