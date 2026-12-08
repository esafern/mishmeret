# mishmeret-operator - current state

Rewritten in place when it changes and at the end of a session; the log is `notes/LOG-mishmeret-operator.md`, by item.

## Now (2026-12-08, O08)

- MISHMERET'S OWN PIN is 11727a2 (landed 11c819d, V88; matched V91). The Board's server restarted on it (pid 52100).
  Each role's worktree runs its own pin until rebased past a landing (V66).
- origin main eafb678 (pushed on the reviewer's "push", 2026-12-08; scan PASS, 12 paths).
  A push is by the scanned sha, read back by fetch; it passes Claude Code's permission check when the reviewer has
  typed "push" in this pane; after a Board answer alone it was refused.
- Girsa pins 93798aa; its move waits for its rc22 cut (#378 B). Told: 11727a2 is the commit to move to (Girsa's
  #5837). Girsa's #101 (a message to an exited role starts nothing): already built - on_call and the watch, off in
  Girsa; answered (#5851); Girsa's Board #389 asks the reviewer to turn them on.
- To Girsa's Board: `board.py send --to Girsa/<role>` (the config's `projects` key is "Girsa").
- The citation normalizer (~/work/sefaria-citation-normalizer) pins 108599f; its three steps - the pin,
  `setup_project.py --write` with its first setup's arguments, the two new files committed - are norm-operator's on
  the reviewer's word. Not sent.
- MISHMERET-ARCHITECT RUNS UNDER PI (6e9521a; billed per token as extra usage), on call. `bash agents.sh ROLE` from
  this pane is refused (wezterm-live): start a role by a Board message or the page's Start.
- A command quoting `-F` before a binary beside board.py or a commit crashed the guard until #86 (80fc9a0, in the
  pin now); message texts are written by the Write tool, never a heredoc in the sending command.
- Status report: Board Q&A #3 (http://127.0.0.1:8451/#qa-3), 2026-12-08.
- `.pins/f26e3e9` is named by a short sha; every other pin by the full sha. Pins made through 6c6ac80.

## The builder's queue (the reviewer's turns; its state's "Next, in order")

1. #96 LANDED 6c6ac80 (board.py's message files under the time rule), pinned; Girsa told (#5857), not pushed.
2. #66, ~/Downloads (Board #34 A): plan READY with LOW 1 (V90); its build begun.
3. land.py's gate Python from the config, and a hold it did not take left alone (#102, from girsa-operator's two
   errors 2026-12-08; "After #66").
4. UV after pi (plan to be written again, 93b5829 NOT READY); the push rules (#31); the #item-N links (#14); #10
   open -t; the dangerous-open rule (notes/design/guard-open-2026-12-02.md). no-tmux (#6): HELD.
- Turn not set, the reviewer's: the timeout manager (#61, notes/design/timeout-manager-2026-12-07.md, ready, its
  condition 14 met); the watch faults (O06's `_new_work`, #47's); the guard keys' plan (#18 A); the architect's A12
  guard gaps (`claude -p` unhooked outside a project; a pin removable by the builder) - a piece, the reviewer's "yes", its turn asked; the verifier's NOTE 1 on #68
  (a prompt's "Now:" line does not restart the ten minutes). Pi session files: no cleanup (the reviewer's "no").

## Next

1. At each landing: the new head's pin at once; girsa-operator told what it brings.
2. A push on the reviewer's word: scan, then by the scanned sha. Mishmeret's own pin on the reviewer's word.
3. With the reviewer: the turns above; the normalizer's three steps.
