# The plan's review: Mishmeret's own lane check takes --range and --plan (notes/PLAN-LANE-RANGE.md)

mishmeret-verifier, 2026-12-01 17:13, on `builder-lane-range` 1ce8dd9 (on main ec1cd8c). The prototype was copied
from the builder's worktree (`.claude/lane_check.py`, shasum c351cd0) together with its test. The plan's review,
once.

**Verdict: READY.** One NOTE and one NIT, for the builder to take or leave.

## Does the case occur?

Yes, checked before reading the code, and the case was run, not only read:
- `python3 .claude/lane_check.py mishmeret-verifier --range main..mishmeret-verifier` exits 2, and so does `--plan`.
- land.py at f127816 passes `--range` for the range (:408) and per commit in `unworded()` (:104-116), and passes
  `--plan`.
- `git rev-list --count main..mishmeret-verifier` gives 6.
- **The landing, run.** In a scratch clone of main 9d2ee4f, with a worktree on this role's branch, a scratch Board
  (`MISHMERET_BOARD_DIR`) and scratch pins (`MISHMERET_DIR`), `land.py land mishmeret-verifier notes` gave rc 2,
  "REFUSED: the lane check refused the range". Scratch main stayed at 9d2ee4f.

## The measure, re-run

- **A landing as mishmeret-verifier**, the one the plan could not run. I committed the prototype on scratch main
  (0730f75) and ran the same landing. It gave rc 0: "3 paths in 0730f75..HEAD", PASS, "LANDED 0730f75e..cd83e220 on
  main", all six of this role's commits. Live main (9d2ee4f) and the live branch (6ff5ec3) were unchanged.
- **The plan's by-hand measures**, in the scratch clone, each as the plan says:
  - f127816's range: PASS;
  - f8e09c7's: FAIL, four `.claude/` paths;
  - d863cc4..3012e05 with `--because "yes go ahead"` and `--plan notes/PLAN-OWN-FINISH.md`: PASS, the four
    reported on the reviewer's word;
  - `--plan notes/LOG.md`: FAIL, "its first section is none";
  - `--range` with no value: exit 2.
- **The suite**, on 1ce8dd9 with the prototype's two files: 239 collected, 239 passed.
- **The builder's two mutations**: the range ignored (`diff --cached` always) is RED, and the plan's failure taken
  out is RED. Each fails the new range test (1 failed, 8 passed).
- **Not re-run**: the builder's own code landing with its gate. Its lane check calls are the same ones measured
  above.

No design question went to mishmeret-architect. On DON'T REINVENT THE WHEEL: the range is read as the first
project's check reads it (`git diff A..B`, its check_lane.py:163 and :172). The plan check is a part of that check's
rule 7. Mishmeret ships no lane check of its own to reuse, since a project supplies its own (README).

## NOTE 1 - plans with no `##` section

2 of the 34 plans on main have no `##` section at all: notes/PLAN-AUDIT-FIXES-LANE-CHECK.md and
notes/PLAN-KNOWN-GAPS-SEVEN-LANE-CHECK.md (each plan's first `## ` line, read). A round named by either would be
refused. The first project's rule leaves a plan first committed before it unread (its CASE_FROM, check_lane.py
:480-482). Either write the 2 down as the rule's cost, or take the same exemption.

## NIT 1 - a plan not in the tree

`--plan` naming a file that is not in the tree raises FileNotFoundError: a traceback and exit 1, not the check's
own line. In the scratch clone, `--plan notes/NO-SUCH.md` did this. land.py's `named_plan` checks the plan at HEAD
first, so only a run by hand meets it. The first project reads the plan as landed, at the range's end
(check_lane.py:339). `git show <end>:<plan>` would give both that and a failure line of the check's own.
