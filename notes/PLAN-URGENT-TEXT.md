# The [urgent-only] refusal names the Board's stand-in (#160)

## The case

mishmeret-operator, probing the own pin move to bbb99fa (2026-12-09, message #160): the refusal the watch faults
added (notes/PLAN-WATCH-FAULTS.md, item 12) teaches "`python3 agents.sh send --role mishmeret-operator --to <role>
--text-file F`", a command that fails. role_guard.py built the path from `MISHMERET_AS`. agents.sh sets that variable
for every session it starts, and a hook inherits the session's environment; a hook run by its stand-in gets the
stand-in's own path (`.claude/hooks/role_guard.py`, mishmeret_shim.py's `_prepare`). Neither is the Board's. The
plan counts on that first refusal to teach each running role the new rule, so the fault costs the teaching.

mishmeret-verifier's V105 LOW 1 (#161, #162) found the same through the real hook: the shim sets the variable to the
stand-in it runs, so in every session the refusal teaches "python3 .claude/hooks/role_guard.py send ...", which,
run as taught, exits 0 with no output and no row (main() finds no JSON on stdin) - the sender believes its message is
on the Board, and it is lost. The guard's tests set no MISHMERET_AS, so none saw it.

board.py's own texts (:204, :1290) read the same variable rightly: the Board's stand-in sets it for its own process.
land.py names the Board's stand-in by its place beside the shim (V67 LOW 1), as the briefs do.

## What changes

- role_guard.py's message_refusal names `python3 .claude/board/board.py send --role <role> --to <role> --text-file
  F`, the stand-in by its place, as the briefs say it; it no longer reads `MISHMERET_AS`.
- tests/test_guard.py: the SendMessage test runs the hook with `MISHMERET_AS=agents.sh`, as agents.sh's sessions
  have it, and asserts the whole taught command. Since the line reads no variable, one value stands for the shim's
  too. With the old line put back it is RED (u160-stand-in-by-place in
  notes/watch-faults/mutations.json).

No Bash rule changes, so rule 45 has nothing to compare: the text is a SendMessage refusal's alone.

## Process

The operator asked for the fix ahead of #102, now, during the own pin move. A one-line fix, so the plan and the
build go to mishmeret-verifier for one check together; the verifier may ask for them apart.

## Files

- mishmeret/role_guard.py, tests/test_guard.py, notes/watch-faults/mutations.json, notes/PLAN-URGENT-TEXT.md
