# mishmeret-verifier - current state

Rewritten in place when a check ends and at the end of a session; the log is `notes/LOG-mishmeret-verifier.md`.

## Now

- No piece in check. Nothing has been checked yet: until this role's first session (2026-12-01, at main d863cc4),
  the first project's girsa-verifier checked Mishmeret's pieces. Its reviews are in that project's design-study/.
- The worktree `~/work/mishmeret-verifier` is on its own branch and was fast-forwarded to main d863cc4.
- Sent: a NOTE to mishmeret-builder (V01). The watch cannot finish a Mishmeret role, because the config names no
  `night.finish_exit_command` and the settings name no Stop hook. No answer is owed to this role.

## Next

1. The builder's next piece, to check when it is sent. It put V01's gap first in its next (its log M32, 15:51): the
   finish commands, their command files and finish_hook.py on Stop for Mishmeret's own project. That piece waits on
   the reviewer's word and timing, since it adds a Stop hook to every Mishmeret session. After it: the watch makes
   no pane for a role live outside its agents.sh pane.

## How to resume

- The start reads, then the inbox. A plan or build sent by SendMessage reaches the session while it runs. One sent
  while it is down comes as a Board message, which starts it.
