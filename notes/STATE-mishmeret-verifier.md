# mishmeret-verifier - current state

Rewritten in place when a check ends and at the end of a session; the log is `notes/LOG-mishmeret-verifier.md`.

## Now

- Reviewed (the plan's review, once): notes/PLAN-OWN-FINISH.md at `builder-own-finish` 726267d - READY ONCE
  REVISED, notes/reviews/own-finish-2026-12-01.md (V02). Its build's check is not done: it comes at the build's
  final commit. Before this role's first session (2026-12-01), girsa-verifier checked Mishmeret's pieces.
- The worktree `~/work/mishmeret-verifier` is on its own branch and was fast-forwarded to main d863cc4.
- Sent: a NOTE to mishmeret-builder (V01). The watch cannot finish a Mishmeret role, because the config names no
  `night.finish_exit_command` and the settings name no Stop hook. No answer is owed to this role.

## Next

1. The own-finish build's check, once, at its final commit. Check that MEDIUM 1, both NOTEs and the NIT are answered
   in the plan or the build. Then: the suite on a copy, each mutation re-run, measure.py and repeat.py re-run on the
   build's tree, and the live case run. Scratch: `<scratchpad>/own/` (measure.py with the pin from MISHMERET_DIR,
   repeat.py, wt/ = 726267d, mm/.pins/5e1a1f8).
2. After it, the builder's next piece: the watch makes no pane for a role live outside its agents.sh pane.

## How to resume

- The start reads, then the inbox. A plan or build sent by SendMessage reaches the session while it runs. One sent
  while it is down comes as a Board message, which starts it.
