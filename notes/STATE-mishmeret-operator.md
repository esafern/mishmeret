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

1. THE WATCH FAULTS (#117, #123-#126; plan V100): the build 40ace4f VERIFIED (V103), LANDED-READY once LOW 1-2's
   round returns to the verifier. AT ITS LANDING, AT ONCE, on the reviewer's "Yes, move at landing" (2026-12-09):
   pin it, move Mishmeret's own pin to it (one commit, whatever config the landing names; the verifier's check; the
   Board restarted) - the briefs say "Board only, the watch rings" while the pinned watch rings no Claude Code role
   (V103 NOTE 4). Then read the README and docs/REFERENCE.md whole (the builder brings In progress, Messages between
   roles and Each session's record, #141) and fix the rest. GIRSA'S NOTICE then: the SendMessage rule (URGENT: only,
   the keep-alive from the operator in one line of at most 200 characters - 8 of Girsa's are longer, V103 NOTE 2),
   the briefs' SENDING lines, every message rung by the watch (Girsa's is off).
2. #102, land.py's gate Python from the config and a hold it did not take left alone.
3. The A12 guard gaps: `claude -p` unhooked outside a project; a pin removable by the builder; an interpreter heredoc
   writing a tracked file (#142).
4. The timeout manager (notes/design/timeout-manager-2026-12-07.md).
5. The guard keys (guard.sensitive_paths, guard.scripts; #109).
6. UV after pi; the push rules (#31); the #item-N links (#14); #10 open -t; the dangerous-open rule. no-tmux: HELD.
- Turn not set: #107, a new project's roles start with no brief; with it #111 (setup_project.py's "as it is" for a
  guard hook narrower than "*") and #123 (no Board from setup_project.py). The verifier's NOTE 1 on #68. A Claude
  Code hooks bridge for pi, published from Mishmeret's tree: at the architect first (#150, #151 - nothing to
  upstream). Pi session files: no cleanup.
- Branches left: builder-downloads (#66, landed), builder-no-tmux (HELD), builder-watch-faults (building).
- Pins: a new head pinned at once; a prune keeps those a tree names, the heads past origin, those in notices.

## Done this session (2026-12-09)

- The README split (a511b0f: README.md, docs/REFERENCE.md, docs/board.png), its count test (74fcc99, V102), and the
  reviewer's feedback round (46b61f0); pushed.
- The reviewer's friend (Windows, a clone of 12-07, a hand-made pin gone): a fresh clone for visitor mode.

## Next

1. At each landing: the new head's pin at once; girsa-operator told what it brings.
2. A push on the reviewer's word: scan, then by the scanned sha.
3. With the reviewer: the turns above.
