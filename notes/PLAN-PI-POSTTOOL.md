# pi_guard.ts shows a PostToolUse hook's exit-2 stderr to the model (#170, #178, #192)

## The case

mishmeret-architect's #170 (notes/design/pi-package-2026-12-09.md, "Using one of them instead", main 9037758): when a
PostToolUse hook exits 2, Claude Code shows its stderr to the model; pi_guard.ts's run() reads only a hook's stdout
`additionalContext` and drops its exit code and stderr. The draft check reports a failing draft that way
(draft_check_hook.py:52-54), so under pi a failing draft never reaches the model, and docs/REFERENCE.md's "the draft
check runs" holds only for a passing one. It bites no session today: the first project, the one that wires the check,
runs no pi role. Its turn: the reviewer's "push 170 go" (mishmeret-operator's #192, 2026-12-09 11:22), ahead of the
other A12 guard gaps.

## What changes

- pi_guard.ts's run(): on PostToolUse, a hook's exit 2 with stderr adds that stderr to what the hook said, which the
  `tool_result` handler appends to the tool's result - the architect's fix. An exit 1's stderr is not added: Claude
  Code shows it to the user alone. Other events unchanged.
- tests/test_pi_role.py: the hooks test adds two Bash-matched PostToolUse hooks, one exiting 2 with "A FAILING
  DRAFT" on stderr and one exiting 1 with "NOT FOR THE MODEL"; the first reaches the tool's result, the second does
  not. p1 (the line taken out) and p2 (any non-zero exit) RED (notes/pi-posttool/mutations.json).
- docs/REFERENCE.md's pi passage says so.

## Process

A few-line fix the architect designed, so the plan and the build go to mishmeret-verifier for one check together, as
for #160 (notes/PLAN-URGENT-TEXT.md); the verifier may ask for them apart. No guard rule changes: rule 45 has nothing
to compare.

## Files

- mishmeret/pi_guard.ts, tests/test_pi_role.py, notes/pi-posttool/mutations.json, docs/REFERENCE.md,
  notes/PLAN-PI-POSTTOOL.md
