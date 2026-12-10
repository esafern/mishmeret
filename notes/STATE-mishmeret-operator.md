# mishmeret-operator - current state

Rewritten in place when it changes and at the end of a session; the log is `notes/LOG-mishmeret-operator.md`, by item.

## Now (2026-12-10, O11)

- Girsa's #226 (M4 addendum) answered: the architect's #229 (0835d5f; M4 unchanged, condition 13 a test), sent to
  Girsa (#6060). Pins are named by the full sha (the shim's lookup; O11 fixed four short ones).
- #199 LANDED 3977cd0..167da29 (V119, #235), pinned; Girsa told (#6094, the three items). Board #41 A:
  pushed 2b1c430.

- MISHMERET'S OWN PIN is 167da29, past #199 (LANDED 27d4eaf, V121, with the architect's "percentile": 95; Board
  #41 A). The Board's server runs it (pid 47397); the roles told (#240-#242). The one-doorbell rule is live: messages go by
  `board.py send` alone; SendMessage only for an URGENT: pointer or another project's role (Girsa's
  watch is off). Each role's worktree runs its own pin until rebased past a landing (V66).
- #170 (pi_guard.ts shows a PostToolUse hook's exit-2 stderr) LANDED a647ac5 (V113), pinned with main eec7826;
  Girsa told (#6005; nothing for it, no pi role).
- origin main 2b1c430 (Board #41 A, O11; scan PASS, 33 paths, the messages from a file; read back by fetch). A push is by the scanned sha. The scan's command is
  in the brief (THE PUSH).
- Girsa pins 93798aa; its move waits for its rc22 cut (#378 B); told 11727a2 or later (#5837), #66 (#5912), and
  the watch faults (#5985), corrected to c244ca0 or later (#5998), now 5586679 or later (#6001, with its shim
  test failing under MISHMERET_TREE, V111).
  Girsa's Board #389 asks the reviewer to turn on on_call and its watch. To Girsa: `board.py send --to Girsa/<role>`;
  Girsa's own Board command is `.mishmeret/board.py` (not tools/).
- The citation normalizer (~/work/sefaria-citation-normalizer) pins eafb678; norm-operator and norm-builder (pi) run;
  its Board (~/work/norm-board, port 8452) is board.py only - no page (#123) and no watch (no sessions part).
- MISHMERET-ARCHITECT RUNS UNDER PI, on call: Board messages only. `bash agents.sh ROLE` from this pane is refused.
- The state and the log change through the Edit tool alone (a heredoc's write passes the guard, not the brief; #142).

## The builder's queue (the reviewer's turns)

1. DONE: Girsa's idle-exit rule (#199) landed, pushed, our pin moved (27d4eaf); Girsa's own move (#6094) is its.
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
  to it (417b285, V108). #102 landed 5586679 and pushed with it (O09); the own pin
  moved to it (e10fdad, V112). O10: Girsa told #37 A and #38 A (#6006); pushed 8250901 (#39);
  the own pin moved to cb2ab28 (122789f, V117, matched V118); the brief's scan line fixed (ec5e5f7).
- Outside Mishmeret: a pi Contribution Proposal (`@path` for --system-prompt) drafted with the reviewer, kept in
  ~/work/pi-contribution/ (not this repository); posting it is the reviewer's.
- Disposable: this session's scratchpad (drafts on the Board or in commits). Nothing of an earlier day to delete.

## Next

1. First: the start reads; `git rev-list --count origin/main..main` (10 at the finish, 02:25, head efc8dee, all
   pinned; more with this finish); the inbox (0 open at the finish).
2. At each landing: the new head's pin at once; girsa-operator told what it brings.
3. Nothing waits on the reviewer. Main is past origin by this role's notes only (pushed 61a90fe); the next push
   comes when the reviewer asks, or with the idle-limit landing.

The session is ready to clear and exit.
