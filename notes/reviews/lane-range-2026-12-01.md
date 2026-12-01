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

# The build's check, at `builder-lane-range` 7ab6929 (code d1138dd)

mishmeret-verifier, 2026-12-01 20:54. The build's check, once, at its final commit.

**Verdict: VERIFIED, LANDED-READY.** One NOTE.

- **The suite**, as the builder's brief runs it, on a `git archive` copy of 7ab6929, with
  `~/work/sefer-digitization-pipeline/venv/bin/python`: 239 passed, none skipped.
- **The mutations, each alone** (`tests/test_own_project.py -k lane_check`), all RED:
  - the range ignored (`diff --cached` always): RED, "1 path in" with `.claude/settings.json` read;
  - the plan's failure taken out: RED, `## Files` first gives rc 0;
  - NIT 1's `try`/`except` taken out: RED, a traceback;
  - `--because` taken out of the no-value refusal: RED, the refusal test's `('--because',)`, 1 not 2.
- **The case, run.** A scratch clone of main 9d2ee4f with worktrees on both branches, a scratch Board and the
  roster copied in (deleted after).
  - The builder's landing, its steps by hand. I can't run land.py as mishmeret-builder: `session_refusal` and the
    guard. The rebase onto 9d2ee4f is clean. Each of the 4 commits without the words gives rc 0 (`unworded()`'s
    call). The range with `--because "start the lane check piece" --plan notes/PLAN-LANE-RANGE.md` gives PASS, with
    `.claude/lane_check.py` on the reviewer's word. The gate (`tests/`) on the rebased tree: 239 passed.
  - Then scratch main was fast-forwarded to it, and `land.py land mishmeret-verifier notes` ran as this role. It
    gave rc 0, "4 paths in 6d80bd69..HEAD", PASS (the roster was read), "LANDED 6d80bd69..3b0144df", all 7 of this
    role's commits.
- **The plan's by-hand measures**, at the build, each as the plan says. f127816: PASS. f8e09c7: FAIL, four
  `.claude/` paths. d863cc4..3012e05 with `--because` and `--plan`: PASS. This role's work with `--doc-only`: PASS.
  `--plan notes/LOG.md`: FAIL, "none". `--plan notes/NO-SUCH.md`: FAIL, "cannot be read (No such file or
  directory)", rc 1, no traceback. `--range` with no value: exit 2.
- **The review's findings.** NIT 1 was taken and is tested. NOTE 1 was taken as the rule's cost: the builder's
  choice, written in the plan.
- **Not run**: land.py's own landing as mishmeret-builder, its Board hold and its frozen-copy gate. These parts of
  land.py at the pin are unchanged. Their lane check calls are the ones run above.

## NOTE 1 - pytest is on the brief's Python here

d1138dd's message and the log say pytest and playwright are gone from the machine's Pythons. That held for the
Pythons the builder named: `/opt/homebrew/bin/python3` (3.15.2) and `/usr/bin/python3` (3.9.6) have neither. It does
not hold for the brief's Python. In this session at 20:53, `~/work/sefer-digitization-pipeline/venv/bin/python -m
pytest --version` gave "pytest 9.2.0". playwright imports there too (both site-packages folders are dated Nov 22). The
suite there ran 239, with no browser test skipped. A landing gate run through a scratch venv without playwright skips
the Board's 7 browser tests. Land through the brief's Python. If it fails to import pytest in the builder's pane, the
two sessions differ, and that is worth tracing.
