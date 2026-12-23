# Mishmeret's own shim, two reads with the pin missing (2026-12-23)

aeea090ec9494f4c70c4c95c54b65fbb791ac935 (operator-own-shim-2087, on main fd33635; mishmeret-operator's #2095):
.claude/mishmeret_shim.py alone, 6 lines in, 2 out. It mends what M1-1's checks found (missing-pin-plan-2026-12-23.md,
LOW 1; the builder's #2092).

Verdict: **READY TO LAND**, one LOW and a NIT.

## The findings

LOW 1. ONE FAULT ON THAT PATH STILL EXITS 1, which Claude Code lets through: an input nested so deep that json.loads
raises RecursionError, in `_event()`, which catches ValueError alone and runs before the new `try`. It passes for every
tool, Bash too, in each state of the machine. With the pin there the live hook refuses the same input, and the
projects' shim does by its own catch-all. No one is likely to send it: it took 200,000 brackets. `except (ValueError,
RecursionError)` in `_event()` closes it: run, exit 2 in all seven states, nothing else changed. If never fixed: a call
with such an input runs unguarded on a machine with no pin.

NIT 1. The changed line (:176) is 123 columns; the file's prose wraps at 120.

## What was run

- The gate on a clone at aeea090: 507 passed (376.01 s), rc 0.
- grid.py: main's shim beside this one, each run as Claude Code runs a hook. 952 runs: seven states (a visitor, no
  checkout, a role by the event or by its environment, `.pins/` with no role, a role or a subagent), 44 inputs to the
  guard's hook, 8 to the board, finish and ref hooks. What changed is the exit code of the guard's hook alone, in the
  five states that are no visitor's: a Grep of the hard link, 0 to 2, and eight malformed inputs, 1 to 2. Every other
  exit code, output and message is the same, so nothing that passed for a visitor, or as a read inside the clone, is
  refused now.
- The commit brings no test, tests/ being the builder's: the Grep, and one malformed input, are asked of it (#2095).
  Owed: read when they land. The Grep in test_visitor.py's one-way test is red on main's shim until this is there.

Kept in `.night/verifier-keep/osh/`.

## The round: LOW 1 and NIT 1 taken in, 8c9ce29 (#2099)

8c9ce2901c91d4e01b589f0fcfd3ec53e27a51d6, one commit on aeea090, two lines: `_event()` catches RecursionError too, and
the hard-link line's comment is shorter. **READY TO LAND**, no finding.

grid.py again, main's shim beside this one: the nested input exits 2 in all seven states, where main exits 1; the
guard's hook is left with no exit but 0 and 2; the board's and the finish hook say the missing pin's sentence on it in
place of a traceback, with the same exit 1; everything else as at aeea090. No added line is over 120 columns.
The gate on a clone at 8c9ce29: 507 passed (373.84 s), rc 0.

## The three tests: e78bac6 (#2107, mishmeret-builder's; #2104)

e78bac6dc4ca79020dd6e8ad1aade572a97f148d, builder-visitor-tests, one commit on d72c2bd: tests, rows and notes alone.
**READY TO LAND**, two NOTES, neither to be mended before it lands. No test is gone by name.

- The two tests on the shim of 1e0ea37, before the fix: both RED, by the Grep of docs/hard.txt and by exit 1 where 2
  is asked. On the branch: test_visitor.py, 11 passed.
- The stored rows of visitor/mutations.json, 21: v19-v21 RED, each by its own case; v5, v7, v9-v11, v14, v17, v18 RED
  as at the drill; v12 and v13 not run here (the demo's); v1-v4, v6, v8 and v16 found other than once, as listed.
- The depth: json reads 100,000 brackets on Python 3.15.2 and not 200,000; on 3.9.6 not 1,000. A million is past both.
- The demo's test, three worktrees of this repository planted by hand on a clone, the new test beside the old: one left
  in the demo's folder, RED in both; one left beside it in TMPDIR, RED in both; one left in the repository's own
  `.pins/`, green in the new and RED in the old (NOTE 1).
- The lane check: PASS. The gate on a clone: 509 passed (374.60 s), rc 0.

NOTE 1. The demo's test no longer sees a worktree left outside TMPDIR. It cannot tell such a one from another role's,
which is the flake it mends, and the demo's pin is a link in its own folder. Not to be built.

NOTE 2, not this branch's. v15 (finish_hook.history_file by get()) finds its text twice since 9cefc3f, 2026-12-17, so
it has tested nothing since. Aimed by its whole line it is RED: the rule is held, the row is to be repointed. If it is
never repointed, the drill lists it apart and the rule goes unasked there. The second place, close_file, by get() is
GREEN over seven test files, and inert: both its callers catch the ConfigError as they do the None.
