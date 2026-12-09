# mishmeret-operator - current state

Rewritten in place when it changes and at the end of a session; the log is `notes/LOG-mishmeret-operator.md`, by item.

## Now (2026-12-09, O09)

- MISHMERET'S OWN PIN is 1ab848e, the watch faults and the refusal's taught-command fix (landed 417b285, V108; the
  reviewer's "Move it now", 2026-12-09 10:57). The Board's server runs it (pid 60568, 11:11); the watch rings on it. The one-doorbell rule is live: messages go by
  `board.py send` alone; SendMessage only for an URGENT: pointer, a keep-alive, or another project's role (Girsa's
  watch is off). Each role's worktree runs its own pin until rebased past a landing (V66).
- #102 (land.py's gate on the config's Python, a hand hold kept) LANDED 5586679 (V111), pinned. The own pin is
  still 1ab848e; its move past 5586679 waits for the reviewer's word.
- origin main 5586679 (the reviewer's "push 170 go", 2026-12-09 11:22; scan PASS, 15 paths, the 10 messages too;
  read back by fetch). A push is by the scanned sha; it passes Claude Code's permission check on "push" typed or
  answered in this pane, not on a Board answer. The range scan reads no message: pass them in MISHMERET_COMMIT_MESSAGE.
- Girsa pins 93798aa; its move waits for its rc22 cut (#378 B); told 11727a2 or later (#5837), #66 (#5912), and
  the watch faults (#5985), corrected to c244ca0 or later (#5998), now 5586679 or later (#6001, with its shim
  test failing under MISHMERET_TREE, V111).
  Girsa's Board #389 asks the reviewer to turn on on_call and its watch. To Girsa: `board.py send --to Girsa/<role>`.
- The citation normalizer (~/work/sefaria-citation-normalizer) pins eafb678; norm-operator and norm-builder (pi) run;
  its Board (~/work/norm-board, port 8452) is board.py only - no page (#123) and no watch (no sessions part).
- MISHMERET-ARCHITECT RUNS UNDER PI, on call: Board messages only. `bash agents.sh ROLE` from this pane is refused.
- The state and the log change through the Edit tool alone (a heredoc's write passes the guard, not the brief; #142).

## The builder's queue (the reviewer's turns)

1. #170, pi_guard.ts dropping a hook's exit-2 stderr: first of the A12 gaps (the reviewer's "push 170 go"; #192).
2. The rest of the A12 guard gaps: `claude -p` unhooked outside a project; a pin removable by the builder; an
   interpreter heredoc writing a tracked file (#142).
3. The timeout manager (notes/design/timeout-manager-2026-12-07.md).
4. The guard keys (guard.sensitive_paths, guard.scripts; #109).
5. UV after pi; the push rules (#31); the #item-N links (#14); #10 open -t; the dangerous-open rule. no-tmux: HELD.
- Turn not set: #107, a new project's roles start with no brief; with it #111 (setup_project.py's "as it is" for a
  guard hook narrower than "*") and #123 (no Board from setup_project.py). The verifier's NOTE 1 on #68. Pi session
  files: no cleanup. DROPPED: a pi package (#152, #170 - neither build one nor use pi-code; "Yes, drop it").
- Branches left: builder-downloads (#66, landed), builder-no-tmux (HELD), builder-watch-faults (landed).
- Pins: a new head pinned at once; a prune keeps those a tree names, the heads past origin, those in notices.

## Done this session (2026-12-09)

- The README split (a511b0f: README.md, docs/REFERENCE.md, docs/board.png), its count test (74fcc99, V102), and the
  reviewer's feedback round (46b61f0); pushed.
- The reviewer's friend (Windows, a clone of 12-07, a hand-made pin gone): a fresh clone for visitor mode.
- The watch faults landed (82434436) and the own pin moved to it (f1d863e); the README and reference read whole after
  (dc3d3b2, the /new sentence). The refusal's fix (c244ca0) landed overnight; pushed at 1ab848e; the own pin moved
  to it (417b285, V108). #102 landed 5586679 and pushed with it (O09). A stray background fork of the last operator
  session (pid 80602) stopped on the reviewer's word.

## Next

1. At each landing: the new head's pin at once; girsa-operator told what it brings.
2. A push on the reviewer's word: scan, then by the scanned sha.
3. With the reviewer: the own pin past 5586679 (asked in the pane, O09); the turns above.
