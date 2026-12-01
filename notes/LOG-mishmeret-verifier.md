# Mishmeret's verifier - the log

Findings, decisions and open work, each the moment it is known; a time from `date`. One item per check, newest first
(`V01.`, `V02.` ...); what git records is not repeated here. Each message sent is recorded here.

- **V01.** 2026-12-01 15:51 - the first session, at main d863cc4, not a check. The watch started it at 15:49:22
  in pane %5, "with mishmeret-builder" (`next.log`; `MISHMERET_WOKEN`). This was the watch's first start of a real
  claude. Inbox: 0 open. Seen: the watch cannot finish a Mishmeret role. `.claude/mishmeret.json`'s `night` names
  no `finish_command` or `finish_exit_command`, so agents.sh:248-249 types nothing when a role is due its finish.
  `.claude/settings.json` names no Stop hook, and there is no `.claude/commands/`. Sent to mishmeret-builder as a
  NOTE by SendMessage (15:50). mishmeret-operator was not running, so no copy went to it. The builder's answer
  confirmed the gap: the first project has all four parts, and Mishmeret's own project has none, a gap left by step
  3. The builder put it first in its next; it waits on the reviewer's word and will come here for its check.
