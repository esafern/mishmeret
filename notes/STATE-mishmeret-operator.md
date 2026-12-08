# mishmeret-operator - current state

Rewritten in place when it changes and at the end of a session; the log is `notes/LOG-mishmeret-operator.md`, by item.

## Now (2026-12-08, O08)

- OWN PIN MOVE to ed3b020 ("Move it now", 2026-12-08): 7c35d00 on own-pin-ed3b020 (~/work/mishmeret-ownpin-ed3b020)
  with guard.handover in the same commit; at the verifier (#122); on READY TO LAND: land, restart the Board, remove
  the worktree and branch.
- MISHMERET'S OWN PIN is 11727a2 (landed 11c819d, V88; matched V91). The Board's server restarted on it (pid 52100).
  Each role's worktree runs its own pin until rebased past a landing (V66).
- origin main 6d493a1 (pushed on the reviewer's "Push now", 2026-12-08; scan PASS, 18 paths; read back by fetch).
  A push is by the scanned sha, read back by fetch; it passes Claude Code's permission check when the reviewer has
  typed "push" in this pane or answered it here; after a Board answer alone it was refused.
- Girsa pins 93798aa; its move waits for its rc22 cut (#378 B). Told: 11727a2 is the commit to move to (Girsa's
  #5837). Girsa's #101 (a message to an exited role starts nothing): already built - on_call and the watch, off in
  Girsa; answered (#5851); Girsa's Board #389 asks the reviewer to turn them on.
- To Girsa's Board: `board.py send --to Girsa/<role>` (the config's `projects` key is "Girsa").
- The citation normalizer (~/work/sefaria-citation-normalizer) pins 108599f; its three steps - the pin,
  `setup_project.py --write` with its first setup's arguments, the two new files committed - are norm-operator's on
  the reviewer's word; its instructions and a first prompt for norm-operator (never run) given to the reviewer.
- MISHMERET-ARCHITECT RUNS UNDER PI (6e9521a; billed per token as extra usage), on call. `bash agents.sh ROLE` from
  this pane is refused (wezterm-live): start a role by a Board message or the page's Start.
- A command quoting `-F` before a binary beside board.py or a commit crashed the guard until #86 (80fc9a0, in the
  pin now); message texts are written by the Write tool, never a heredoc in the sending command.
- Status report: Board Q&A #3 (http://127.0.0.1:8451/#qa-3), 2026-12-08.
- Every pin is named by its full sha (the short-named f26e3e9 pruned).

## The builder's queue (the reviewer's turns, message #105; the builder's #106 took it so)

1. #66, ~/Downloads: LANDED ed3b020 (V94, V95, V96), pinned, pushed; girsa-operator told (Girsa #5912): Girsa's
   pin move past it adds guard.handover in the same commit; 4 Girsa commands newly refused.
2. The watch faults ("5a - next"): O06's `_new_work`; #47's `at_shell` and `start_bounded`. (#113, a "missing" history
   link, WITHDRAWN as #115: the list links at board_server.py:338; the operator misread a cut line - V93.) In
   its place, #117 ("With the watch faults"): links readable on the dark page everywhere (girsa-ui-steward's color),
   the history page's title "<name> - <role>, <session>", one named window for every history link, no link where no
   history exists ("Yes, hide them").
3. #102, land.py's gate Python from the config and a hold it did not take left alone.
4. The A12 guard gaps ("g-g before uv"): `claude -p` unhooked outside a project; a pin removable by the builder.
5. The timeout manager ("t-m right after g-g"; notes/design/timeout-manager-2026-12-07.md).
6. The guard keys (guard.sensitive_paths, guard.scripts; #18 A; "5b yes", #109).
7. UV after pi; the push rules (#31); the #item-N links (#14); #10 open -t; the dangerous-open rule. no-tmux: HELD.
- Turn not set: a new project's roles start with no brief (setup_project.py writes only the agent file; the
  normalizer's norm-operator never ran) - #107, the reviewer's "add that to to-do"; joined by #111, its "as it is"
  for a kept guard hook narrower than "*" (the normalizer's four-tool matcher);
  the verifier's NOTE 1 on #68. Pi session files: no cleanup (the reviewer's "no").
- The citation normalizer's move to eafb678: its instructions on the reviewer's clipboard (2026-12-08) for
  norm-operator - the pin by hand in its config, setup_project.py after it, the commit, the ref hook.
- Branches: 45 merged or already-on-main deleted 2026-12-08 (the reviewer's "clean builder branches"); left:
  builder-downloads (#66, landed), builder-no-tmux (HELD, 5 commits not on main).
- PINS PRUNED (the reviewer's "prune yes", 2026-12-08): 360 removed, 9 kept (30 MB) - those a tree names, the heads
  past origin, those named in notices; a new head is still pinned at once; the next prune keeps the same.

## Next

1. At each landing: the new head's pin at once; girsa-operator told what it brings.
2. A push on the reviewer's word: scan, then by the scanned sha. Mishmeret's own pin on the reviewer's word.
3. With the reviewer: the turns above; the normalizer's three steps.
