# mishmeret-operator - current state

Rewritten in place when it changes and at the end of a session; the log is `notes/LOG-mishmeret-operator.md`, by item.

## Now (2026-12-09, O10)

- MISHMERET'S OWN PIN is 5586679, #102: land.py's gate on the config's Python (none named here: as before) and a
  hand hold kept (LANDED e10fdad, V112; the reviewer's "yes", 2026-12-09 11:40). The Board's server runs it (pid
  51092, 11:51); the roles told (#202-#204), Girsa (#6004). The one-doorbell rule is live: messages go by
  `board.py send` alone; SendMessage only for an URGENT: pointer, a keep-alive, or another project's role (Girsa's
  watch is off). Each role's worktree runs its own pin until rebased past a landing (V66).
- #170 (pi_guard.ts shows a PostToolUse hook's exit-2 stderr) LANDED a647ac5 (V113), pinned with main eec7826;
  Girsa told (#6005; nothing for it, no pi role). The own pin stays 5586679 until the reviewer says.
- origin main 8250901 (Board #39 A; scan PASS, 19 paths, the 20 messages from a file; read back by fetch). A push
  is by the scanned sha; on #39's Board answer it passed Claude Code's permission check (O10). The scan's command is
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

1. Girsa's idle-exit rule (#196: M1 the p90 limit capped at 2 h, M2 keepalive_due retired, M3 the guard refusing
   KEEPALIVE, M4 `with` once per partner start, M5 tests; Board #36 A). The architect's form: notes/design/
   idle-limit-2026-12-09.md (a2455eb); the reviewer answered Board #37 A (the waits at 95) and #38 A (keep-alives
   removed). The builder's plan notes/PLAN-IDLE-LIMIT.md (234d325) is with the verifier (#208). Girsa told
   (#6002, #6003, #6006); tell it the commit at the landing. At the own pin move past it: mishmeret-architect's
   `"percentile": 95` goes into .claude/mishmeret.json (the piece puts `{"idle": 7200}`; #212). The plan: READY
   ONCE REVISED (V115, dfad949). Girsa's notice at the landing carries V115's LOW 1 (#216): girsa-ui-steward and
   girsa-architect lose "mean" in the pin's own commit (the new reader refuses it at load), and tools/keepalive_due.py
   goes with its row in Girsa's tests/test_pipeline_logic.py:36795 (its assert at :36811 fails the gate otherwise).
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
  moved to it (e10fdad, V112). A stray background fork of the last operator
  session (pid 80602) stopped on the reviewer's word. O10: Girsa told #37 A and #38 A (#6006); pushed 8250901 (#39).

## Next

1. First: the start reads; `git rev-list --count origin/main..main` (0 after #39's push of 8250901); the inbox.
2. At each landing: the new head's pin at once; girsa-operator told what it brings.
3. THE OWN PIN 5586679 -> cb2ab28 (the reviewer's "move pin when ready", 20:12): 391e987 in
   ~/work/mishmeret-ownpin-cb2ab28, with the verifier (#220). On READY TO LAND: land.py land, the Board's server
   restarted, the roles told; the worktree and branch removed.

The session is ready to clear and exit.
