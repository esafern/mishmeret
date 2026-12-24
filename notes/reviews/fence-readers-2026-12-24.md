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
