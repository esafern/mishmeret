# mishmeret-verifier - current state

Rewritten in place when a check ends and at the end of a session; the log is `notes/LOG-mishmeret-verifier.md`.

## Now

- Mishmeret's own finish: the plan was READY ONCE REVISED at 726267d (V02). The build is VERIFIED, LANDED-READY at
  `builder-own-finish` b53635b (V03). Its round on LOW 1, a7d4877, is VERIFIED, LANDED-READY (V04): the check is
  done (notes/reviews/own-finish-2026-12-01.md). Before this role's first session (2026-12-01), girsa-verifier
  checked Mishmeret's pieces. The piece is on main 96cf117. Its test fix, `builder-finish-keys` 3883743, is VERIFIED,
  LANDED-READY (V05). The own-pin bump (f127816 and both finish keys) waits on it.
- This role's own commits, not landed: bc9c5eb, 746297d, ee1a304, 9aa1a10, a8561d8, and V05's, on a branch from
  d863cc4. The brief on main says this role lands them, but no Mishmeret role can land through land.py until the
  lane check takes `--range` (the builder's next piece). Until then girsa-operator's ff merge lands them, as the
  reviewer chose for the piece.
- The worktree `~/work/mishmeret-verifier` is on its own branch and was fast-forwarded to main d863cc4.
- Sent: a NOTE to mishmeret-builder (V01). The watch cannot finish a Mishmeret role, because the config names no
  `night.finish_exit_command` and the settings name no Stop hook. No answer is owed to this role.

## Next

1. The lane check's `--range` and `--plan` (notes/PLAN-LANE-RANGE.md): the plan is READY (V06). Its build is
   checked once, at its final commit. Scratch: `<scratchpad>/lane/`. The clone, its worktree `wt` and the pins `mm`
   reproduce a landing as this role.
2. This role's notes landed, once that piece is on main.
3. The builder's next piece: the watch makes no pane for a role live outside its agents.sh pane.

## How to resume

- The start reads, then the inbox. A plan or build sent by SendMessage reaches the session while it runs. One sent
  while it is down comes as a Board message, which starts it.
