# Our readers find a Claude Code session in a role's own home (the fence's second half, step 1): its check (2026-12-24)

16b1838bb46aa45cc68087e98dee84a8cd42f788 (builder-fence-readers, three commits on 3b3092b7; mishmeret-builder's #2466).
Its plan, notes/PLAN-FENCE-READERS.md, and its build are read in one.

Verdict: **NOT YET** (typed #2481). One MEDIUM, two LOW.

## The builder's two questions

1. Does a seventh reader start from the reviewer's folder alone? One, by hand: LOW 2.
2. Can a role's home put words where a reader trusts them? The answer is MEDIUM 1, on the Board alone, #2481, until its
   fix is on main (#2157).

## Findings

**MEDIUM 1.** On the Board alone, #2481: its runs, what is seen if it is never fixed, a shape tried on a clone, and that
shape's side effects. The architect's condition 33 (notes/design/runner-homes-2026-12-23.md) meets most of it; what 33
lacks, and how far the finding holds this head, is #2483. The builder takes the round and 33 together, checked once.

**LOW 1. "The reviewer's folder first" is pinned by no test.** The two folders turned round in `_in_homes()`: GREEN over
test_pi_piece, test_pi_piece2 and test_board whole (122 passed) and five tests of test_sessions.py. One id in both
folders, in the new test, would pin it.

**LOW 2. Rule 45's record leaves the homes out.** guard-measure's SKILL.md, step 2 (lines 20-22), names the folders to
give extract.py: the reviewer's two. If never fixed, "every command any session ran" lacks each fenced role's, and
nothing says so. A sentence there is enough.

## What was run

- The suite on a clone: 674 passed, 0 failed, 0 skipped, 28 files of 28.
- notes/fence-readers/mutations.json: 9 RED of 9. The five older rows aimed again (q7, q11, u1, w1, s14): each RED; q7,
  q11 and s14 over the nearest files of their selection.
- Our real record, read only, main against the build: `transcript()` for all 140 ids and eight odd ones, each role's
  latest session, the idle waits, the token report of 2026-12-23, the guard's look for 304 of 1,819 ids: no difference.
- A project with the guard alone: `claude --resume` judged as on main.
- The lane check passes with --because "Board #80 A"; main merges clean.

NOT RUN: rule 45 on the record (the guard's change is one look); a true session in a home; the night run; the rest of
three older files' stored rows; the whole suite on the tried shape.

THE PLAN'S PARTS (R64): the design's readers, MM_PROJECTS and the unused argument gone, REFERENCE.md, the drill's rows,
all in the diff. The second step's three (the running sessions, the memory index, an old session's resume) are owed by
the plan's own words.

SIZE: mishmeret/ +54 -39, tests +40 -11. R5's search: `homes`, `project_dir`, `pi_dir`, `transcripts(`. The shared rule
takes the place of pi_files' own copy; `_homes()` repeats one line of fence.py:50, nothing asked.

Scripts: `.night/verifier-keep/fr/`.

## The round, with the architect's conditions 33 and 34 (2026-12-25, #2490)

5c96cdc1f4c3d6a54c74f336bf6d4fd73c7cdf32, two commits more. Verdict: **READY TO LAND**, typed. MEDIUM 1 and LOW 1 are
closed, LOW 2 landed as 874325c8. Two LOW of the round, one of them the architect's (#2493), and a NOTE for the second
step: on the Board alone, in the typed verdict, until they are fixed; neither holds the head.

- The suite: 678 passed, 0 failed, 28 files of 28.
- notes/fence-readers/mutations.json: 30 RED of 30. Nine older rows (q7, q8, q11, q12, u1, b8, p12, s13,
  s14), over the test files nearest to each: RED; w1 not run again.
- The ten cases of the first check and eight new ones, each file alone in one role's home, the waits read as `due` reads
  them after 06:00.
- Our real record, read only, main against the build: 140 sessions' file, role, address, turn's end, last work and
  facts, 40 pi files' facts, the latest sessions, the waits, 17 days' tokens, 383 session lines: no difference.
- The guard: its answer for each of the 140 ids and for 152 of any project's the same. Rule 45 on the 1,880 recorded
  commands that can resume a session: none judged otherwise; nine of them reach the changed line, none for a role's.
- Every caller in mishmeret/ of the look by id gives the role. The lane check passes with --because "Board #80 A"; main
  merges clean.

NOT RUN: a true session in a home; the night run outside its tests; the older rows over their whole selections.

SIZE: mishmeret/ +216 -125, tests +164 -14, against 3b3092b7. R5's search: `except Exception`, `functools.wraps`,
`S_ISREG`, `islink`, `isfile(`: no helper that `or_else` or `_plain` repeats.

Scripts: `.night/verifier-keep/rr/`.

## After it: four small repairs (2026-12-25, #2503, for Board #192 A)

6a64d66fe79ad2ab38a5aa40dfada63a904811a9 (builder-fence-small, one commit on 21c484be). Verdict: **READY TO LAND**
(typed #2504), no finding. It takes #2495's two LOW and the two of fence-architect-2026-12-25.md.

- A first fenced start in a trial project where pi never ran, the real pi, this head as the pin: the folder is made, the
  presence written from inside the fence, and the watch rings the role.
- What the two new lines of `_count` could cost is a true file passed over whole. Counted: our record, 180 files, 94,358
  calls, none refused; a sample of the first project's, 43 files, 13,112 calls, none.
- REFERENCE.md's three lines are those that were run.
- The suite: 683 passed, 0 failed. notes/fence-readers/mutations.json: 32 RED of 32; f30 RED. The lane check passes.

NOT RUN: a true sign-in; the other rows of notes/fence/mutations.json. SIZE: mishmeret/ +5 -2, tests +17 -1.

Scripts: `.night/verifier-keep/sm/`.
