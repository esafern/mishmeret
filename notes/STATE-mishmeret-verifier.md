# mishmeret-verifier - current state

Rewritten in place when a check ends and at the end of a session; the log is `notes/LOG-mishmeret-verifier.md`.

## Now

- Mishmeret's own finish: the plan was READY ONCE REVISED at 726267d (V02). The build is VERIFIED, LANDED-READY at
  `builder-own-finish` b53635b (V03), with LOW 1 and two NOTEs (notes/reviews/own-finish-2026-12-01.md). A code
  round on LOW 1 would come back here once. Before this role's first session (2026-12-01), girsa-verifier checked
  Mishmeret's pieces.
- This role's own commits, not landed: bc9c5eb, 746297d, ee1a304, and V03's. On main, this role's brief still says
  mishmeret-operator lands them. After b53635b lands, the brief says this role lands them itself
  (`land.py land mishmeret-verifier notes`).
- The worktree `~/work/mishmeret-verifier` is on its own branch and was fast-forwarded to main d863cc4.
- Sent: a NOTE to mishmeret-builder (V01). The watch cannot finish a Mishmeret role, because the config names no
  `night.finish_exit_command` and the settings name no Stop hook. No answer is owed to this role.

## Next

1. A code round on LOW 1, if the builder makes one: its check, once. Scratch: `<scratchpad>/build/` (tree = b53635b,
   mmb/.pins/<5e1a1f8's name> = the build's tree, measure.py, repeat.py, live.py).
2. This role's notes landed, as the brief on main then says.
3. The builder's next piece: the watch makes no pane for a role live outside its agents.sh pane.

## How to resume

- The start reads, then the inbox. A plan or build sent by SendMessage reaches the session while it runs. One sent
  while it is down comes as a Board message, which starts it.
