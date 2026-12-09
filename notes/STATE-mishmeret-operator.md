# mishmeret-operator - current state

Rewritten in place when it changes and at the end of a session; the log is `notes/LOG-mishmeret-operator.md`, by item.

## Now (2026-12-09, O08)

- MISHMERET'S OWN PIN is 1ab848e, the watch faults and the refusal's taught-command fix (landed 417b285, V108; the
  reviewer's "Move it now", 2026-12-09 10:57). The Board's server runs it (pid 60568, 11:11); the watch rings on it. The one-doorbell rule is live: messages go by
  `board.py send` alone; SendMessage only for an URGENT: pointer, a keep-alive, or another project's role (Girsa's
  watch is off). Each role's worktree runs its own pin until rebased past a landing (V66).
- origin main 1ab848e (the reviewer's "push", 2026-12-09 10:57; scan PASS, 40 paths; read back by fetch). A push is by the
  scanned sha; it passes Claude Code's permission check on "push" typed or answered in this pane, not on a Board answer.
- Girsa pins 93798aa; its move waits for its rc22 cut (#378 B); told 11727a2 or later (#5837), #66 (#5912), and
  the watch faults (#5985), corrected to c244ca0 or later (#5998: bbb99fa's refusal loses a message, V106 NOTE 1).
  Girsa's Board #389 asks the reviewer to turn on on_call and its watch. To Girsa: `board.py send --to Girsa/<role>`.
- The citation normalizer (~/work/sefaria-citation-normalizer) pins eafb678; norm-operator and norm-builder (pi) run;
  its Board (~/work/norm-board, port 8452) is board.py only - no page (#123) and no watch (no sessions part).
- MISHMERET-ARCHITECT RUNS UNDER PI, on call: Board messages only. `bash agents.sh ROLE` from this pane is refused.
- The state and the log change through the Edit tool alone (a heredoc's write passes the guard, not the brief; #142).

## The builder's queue (the reviewer's turns)

1. #102, land.py's gate Python from the config and a hold it did not take left alone.
2. The A12 guard gaps: `claude -p` unhooked outside a project; a pin removable by the builder; an interpreter heredoc
   writing a tracked file (#142); and pi_guard.ts dropping a hook's exit-2 stderr (#170; the reviewer's "With the
   A12 guard gaps", sent as #178).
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
  to it (417b285, V108; not yet pushed).

## Next

1. At each landing: the new head's pin at once; girsa-operator told what it brings.
2. A push on the reviewer's word: scan, then by the scanned sha.
3. With the reviewer: the turns above.
