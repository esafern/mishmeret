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
