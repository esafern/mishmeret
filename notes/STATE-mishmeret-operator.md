# mishmeret-operator - current state

Rewritten in place when it changes and at the end of a session; the log is `notes/LOG-mishmeret-operator.md`, by item.

## Now (2026-12-07 12:38, O07)

- A push is by the scanned sha, read back by fetch; it passes Claude Code's permission check when the reviewer has
  typed "push" in this pane; after a Board answer alone it was refused.
- Girsa pins 93798aa (its config read in O07; moved 2026-12-03 - this state had fb81b3d, wrong). Told of the check
  wrapper's landing 0478db2 and one live reader 20c487c: Girsa's #378 (#377 withdrawn), its move 93798aa -> 20c487c
  answered B (message #54): it moves after Girsa's rc22 cut and its audits, not before.
- The citation normalizer (~/work/sefaria-citation-normalizer) pins 108599f. Its move to 93798aa found ready from
  Mishmeret's side (the widened foreign rule reaches ~/work/rav-shvat-blog, its cost unmeasured); its three steps - the
  pin, `setup_project.py --write` with its first setup's arguments, the two new files committed - are norm-operator's on
  the reviewer's word. Not sent.
- O06's watch bug: mishmeret/board.py:711 `_new_work` ignores the session's end (the log's O06); in message #44, its
  turn not set by the reviewer.
- `.pins/f26e3e9` is named by a short sha; every other pin by the full sha. Left as is.
- LANDED: the check wrapper (0478db2), one live reader (20c487c) and the pipe wording (a9f50b3), each told to
  girsa-operator; pi piece 1 (2736b71). On the reviewer's "Both, in order" (2026-12-07): MISHMERET'S OWN PIN is 8334e4a
  (landed d525e0d, verifier READY TO LAND; the Board's server restarted, pid 69519); MISHMERET-ARCHITECT RUNS UNDER PI
  (landed 6e9521a, verifier V45; the reviewer: "Go, billed per token" - pi under the Anthropic login bills per token as
  extra usage, not the plan). Started by the watch for message #57, 11:06:26, in %5; pi piece 1's case is the
  verifier's. Seen 11:07: no `.night/pi-sessions/` yet (told the verifier). `bash agents.sh ROLE` from this pane is
  refused by the guard (wezterm-live, term.sh's kill-pane): start a role by a Board message or the page's Start.
- MISHMERET'S OWN PIN is 885d3bf (landed 6fc8f42, V58; #29 A, pi piece 2, the push hole closed; the Board's server
  restarted, pid 85323). .claude/check.py landed f18f854. The live pi case passed all but a night run's close.
- origin main 885d3bf (pushed on the reviewer's "push now"). Girsa told of #29 and the pi pieces (Girsa's #5293) and
  of the push hole closed at 885d3bf, its move's commit now (Girsa's #5359).
- To Girsa's Board: `board.py send --to Girsa/<role>` (the config's `projects` key is "Girsa"; "girsa" is refused).
- The reviewer's ~/Downloads rule (read all; links and new files new-name only; no overwrite or retarget): "builder,
  after pi 2" - message #66; the operator's reading of its four parts not yet decided by the reviewer.
- The builder's queue (the reviewer, O07): one piece of the time rule at its source (#68), stale Board corners (#70;
  notes/GAP-BOARD-CORNERS-2026-12-07.md - the role writes its own corner) and the finish's summary (#74: a 120 s
  pause, a role history file, the Board's link; both runners) - waiting on Board #32, #33; then ~/Downloads (#66).
- pi piece 2 landed (a962226) with the config's `transcripts` {claude, pi} (#31 A); the own pin's next move after
  own-pin-b7dd451 brings it. `"opus"` in the architect's agent file is a fuzzy pi pattern (V45 NOTE 2): Bedrock credentials would
  change its provider.
- Pins made through 6e9521a. Board: no item of this role open. Messages sent in O07: #44-#51, #55-#57.
- Worktrees besides the pins: the main clone and the three roles' (architect e815cbf, builder d2c6ae2 on
  builder-check-wrapper, verifier 93b77dd).

## The builder's order (the reviewer, O05 and O07; messages #30-#33, #44, #49)

1. The check wrapper: LOW 1 fixed, one round to the verifier, landed. At its landing: girsa-operator told what it
   brings, and the verifier's plan LOW 1 - Girsa's bump past it needs a check shim of its own form unless the guard's
   own fallback lands with it.
2. One live reader (notes/design/one-live-reader-2026-12-06.md, 421df20): "After LOW 1, before pi".
   Then pi in two pieces (#18 A), then the whole uv plan (#19 A; #20 A, the shared venv the operator's). The designs:
   notes/design/pi-first-class-2026-12-06.md, notes/design/uv-support-2026-12-06.md. Both plans checked now by the
   verifier ("Both review now", #48). Open: uv conditions 1 and 6 against #19's "the whole plan" (the architect asked).
   guard.sensitive_paths and guard.scripts: their own plan, turn not set. Verifier's checks: pi plan NOT READY
   (a3e71ff), uv plan NOT READY (93b5829), each to be written again. #23 A: mishmeret-architect is the first role run
   by pi; its switch (`"runner": "pi"` in .claude/mishmeret.json, this role's file) made when a pi piece needs it,
   on the reviewer's word then - not before (a pi role today has no hooks, liveness or finish).
3. The push rules: Girsa's operator-push's general rules into mishmeret-push-and-pin (message #31). At its landing,
   girsa-operator told to cut its skill to Girsa's particulars.
4. The #item-N links (message #14), then #10, open -t (message #12).
5. The dangerous-open rule with condition 7 (notes/design/guard-open-2026-12-02.md). At its landing, girsa-operator
   told: osascript refused whole (8 of its own uses on the record).
no-tmux (#6): HELD. A landing does not wake the operator ("no").

## Next

1. At each landing: the new head's pin at once; girsa-operator told what it brings.
2. A push on the reviewer's word: scan, then by the scanned sha.
3. With the reviewer: the watch bug's turn; the normalizer's three steps.
