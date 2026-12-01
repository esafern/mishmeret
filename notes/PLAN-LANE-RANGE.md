# Mishmeret's own lane check reads a landing's range and its plan, so each role here lands its own work

The reviewer, 2026-12-01 16:27 (the log's M32): "girsa-operator now", with this piece next.

## The case

Mishmeret's own `.claude/lane_check.py` refuses `--range` and `--plan` with exit 2 (its docstring: "no one runs
`land.py land` here; the operator merges"). land.py's landing calls it with `--range` on the whole range, and on each
commit when `--because` is given, and with `--plan` for the builder's code (land.py:403-409, `unworded()` :104-116). So
no Mishmeret role can land:
- mishmeret-builder's landing of `builder-own-finish`, 16:27: rc 2, "outside the lane without them" for all eight
  in-lane commits, because each commit's check exited 2;
- mishmeret-verifier holds 6 commits not on main (`git rev-list --count main..mishmeret-verifier`), its reviews;
- the operator's brief :18 ("A LANDING is its own role's, through land.py from its worktree"), finish.md's step 4 and
  the verifier's and architect's briefs all say each role lands its own. Until this lands, a role whose notes sit on
  its branch stops at /finish's step 4 and is not cleared (mishmeret-verifier's NOTE 3).
Every landing today was girsa-operator's ff merge, from outside the project.

THE MEASURE, on a prototype (the change below, in a scratch clone of main ec1cd8c and its worktree; the scratch Board
by MISHMERET_BOARD_DIR, so the live Board took no hold):
1. by hand, at the live repository: f127816's own range PASS; f8e09c7's (the .claude files) FAIL, four paths outside
   the lane; the refused landing's range d863cc4..3012e05 with `--because` and `--plan notes/PLAN-OWN-FINISH.md`
   PASS, the four reported on the reviewer's word; mishmeret-verifier's own work (`main...mishmeret-verifier`,
   `--doc-only`) PASS, its 3 files; `--plan notes/LOG.md` FAIL, "its first section is none"; `--range` with no
   value, exit 2;
2. `land.py land mishmeret-builder code --plan ... --because ...` in the scratch worktree: rc 0. The lane check read
   "3 paths in ec1cd8c..HEAD", the gate ran on the worktree and again on a frozen copy (239 passed), and scratch
   main moved ec1cd8c to 89bb1fd. A landing as mishmeret-verifier is not run: the guard lets a session run land.py
   only as its own role. Its lane check is measured in 1.

A range is read as git's `diff A..B`, between its two ends. A landing rebases first, so `tip..HEAD` holds the
branch's own changes alone. Run by hand on a branch not rebased, it also reads main's newer files, which fails rather
than passes.

## The review (mishmeret-verifier, notes/reviews/lane-range-2026-12-01.md: READY) and the answers

- THE LANDING AS mishmeret-verifier, run by it: on a scratch clone of main 9d2ee4f, `land.py land mishmeret-verifier
  notes` rc 2 ("the lane check refused the range"); with the prototype on scratch main, rc 0, "3 paths in
  0730f75..HEAD", its six commits landed.
- NOTE 1: 2 of the 35 plans open with no `##` section (notes/PLAN-AUDIT-FIXES-LANE-CHECK.md,
  notes/PLAN-KNOWN-GAPS-SEVEN-LANE-CHECK.md); every other opens with `## The case`. TAKEN AS THE RULE'S COST: a round
  landed under either would be refused. Both are applied lane-check halves, and a new piece gets a plan of its own.
  No exemption by date (the first project's CASE_FROM).
- NIT 1: `--plan` naming a file that is not there raised a traceback. TAKEN: it fails with the check's own line,
  "THE PLAN ...: cannot be read (...)". The test has the case.

## Files

- `.claude/lane_check.py`: `--range A..B` reads the range's paths and added lines in place of the staged ones;
  `--plan PLAN` fails when the plan's first `##` section is not `## The case`; an option with no value exits 2; the
  docstring.
- `tests/test_own_project.py`: the refusal case changed to an option with no value; one test of a range (its lanes,
  `--doc-only`, `--because`, the scan of its added lines, nothing staged counted) and of `--plan` - red with each
  taken out.
- notes/LOG.md, notes/STATE-mishmeret-builder.md.

## The choices

- D1. The staged check's own steps, run on the range: no second set of rules. The first project's `--plan` also
  reports each path its plan's Files section does not name, and checks what its case names; neither is taken here
  (the review reads both).
- D2. `.claude/lane_check.py` is the operator's lane (lanes.txt): its commit carries the reviewer's words with
  `--because`.

What it costs: nothing at a commit (the staged path is unchanged). Not changed: land.py (the pin's), lanes.txt.
