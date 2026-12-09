# mishmeret-operator - current state

Rewritten in place when it changes and at the end of a session; the log is `notes/LOG-mishmeret-operator.md`, by item.

## Now (2026-12-09, O08)

- MISHMERET'S OWN PIN is ed3b020 with guard.handover (landed ee133f4, V97, V99). The Board's server runs it (pid
  73323). Each role's worktree runs its own pin until rebased past a landing (V66).
- origin main 46b61f0 (the reviewer's "push", 2026-12-09 01:08; scan PASS; read back by fetch). A push is by the
  scanned sha; it passes Claude Code's permission check on "push" typed or answered in this pane, not on a Board answer.
- Girsa pins 93798aa; its move waits for its rc22 cut (#378 B); told 11727a2 or later (#5837), and #66 (#5912).
  Girsa's Board #389 asks the reviewer to turn on on_call and its watch. To Girsa: `board.py send --to Girsa/<role>`.
- The citation normalizer (~/work/sefaria-citation-normalizer) pins eafb678; norm-operator and norm-builder (pi) run;
  its Board (~/work/norm-board, port 8452) is board.py only - no page (#123) and no watch (no sessions part).
- MISHMERET-ARCHITECT RUNS UNDER PI, on call: Board messages only. `bash agents.sh ROLE` from this pane is refused.
- The state and the log change through the Edit tool alone (a heredoc's write passes the guard, not the brief; #142).

## The builder's queue (the reviewer's turns)

1. THE WATCH FAULTS LANDED 4919cc80..82434436 (V103, V104; the builder's #158), pinned. THE OWN PIN MOVE to bbb99fa,
   on the reviewer's "Yes, move at landing": 59a10c3 on own-pin-bbb99fa (~/work/mishmeret-ownpin-bbb99fa), at the
   verifier (#159). On its READY: land, restart the Board, GIRSA'S NOTICE - the #158 item 2 list (SENDING paragraph,
   the scaffold, keep-alive at most 200 characters with 8 of Girsa's longer, #117's links). The README and reference
   read whole: dc3d3b2, and the architect's /new words (#152). A FAULT to the builder (#160): the [urgent-only]
   refusal names `agents.sh send` in a session agents.sh started (MISHMERET_AS, role_guard.py:2348).
2. #102, land.py's gate Python from the config and a hold it did not take left alone.
3. The A12 guard gaps: `claude -p` unhooked outside a project; a pin removable by the builder; an interpreter heredoc
   writing a tracked file (#142).
4. The timeout manager (notes/design/timeout-manager-2026-12-07.md).
5. The guard keys (guard.sensitive_paths, guard.scripts; #109).
6. UV after pi; the push rules (#31); the #item-N links (#14); #10 open -t; the dangerous-open rule. no-tmux: HELD.
- Turn not set: #107, a new project's roles start with no brief; with it #111 (setup_project.py's "as it is" for a
  guard hook narrower than "*") and #123 (no Board from setup_project.py). The verifier's NOTE 1 on #68. A Claude
  Code hooks bridge for pi: the architect's answer, NOT TO BUILD (#152; notes/design/pi-package-2026-12-09.md,
  ffac782) - for the reviewer. Pi session files: no cleanup.
- Branches left: builder-downloads (#66, landed), builder-no-tmux (HELD), builder-watch-faults (landed),
  own-pin-bbb99fa.
- Pins: a new head pinned at once; a prune keeps those a tree names, the heads past origin, those in notices.

## Done this session (2026-12-09)

- The README split (a511b0f: README.md, docs/REFERENCE.md, docs/board.png), its count test (74fcc99, V102), and the
  reviewer's feedback round (46b61f0); pushed.
- The reviewer's friend (Windows, a clone of 12-07, a hand-made pin gone): a fresh clone for visitor mode.

## Next

1. At each landing: the new head's pin at once; girsa-operator told what it brings.
2. A push on the reviewer's word: scan, then by the scanned sha.
3. With the reviewer: the turns above.
