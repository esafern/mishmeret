# mishmeret-operator - current state

Rewritten in place when it changes and at the end of a session; the log is `notes/LOG-mishmeret-operator.md`, by item.

## Now (2026-12-06 21:59, O07)

- THE HOLD IS LIFTED (the reviewer in this pane, 2026-12-06: "hold lifted"). Their answers in O07: the check wrapper's
  LOW 1 fixed first (one round back to mishmeret-verifier), then it lands; then the two new plans, pi first
  (notes/PLAN-PI-FIRST-CLASS.md, then notes/PLAN-UV-SUPPORT.md), each reviewed, approved on the Board, built; then the
  old order (below, 2-5). Sent as message #44 (builder) and #45 (architect: the design reading of both plans now).
- Committed on the reviewer's word: their README edit and another model's revision of PLAN-PI-FIRST-CLASS.md (0d9c7fa).
  1419fc6 (2026-12-04, plans and README) is the reviewer's own commit, not through land.py.
- origin main 1ba613e (pushed in O07: 5a97bb9..0d9c7fa, 0d9c7fa..f30f9f8, f30f9f8..1ba613e, each on the reviewer's
  "push when ready", by the scanned sha, read back by fetch). main ahead: the own pin d525e0d, the switch 6e9521a,
  the verifier's notes, not pushed.
- A push by this role passes Claude Code's permission check when the reviewer has typed "push" in this pane; after a
  Board answer alone it was refused.
- Mishmeret's own pin: 93798aa (main ed1e149). The Board's server restarted after it (pid 12581).
- The check wrapper: VERIFIED, LANDED-READY at builder-check-wrapper 11a7996 (the branch at d2c6ae2); LOW 1 (214 of the
  first project's 5,202 taught lines do not parse) to be fixed first (notes/reviews/check-wrapper-2026-12-03.md).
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
- Own pin 8334e4a -> b7dd451 and .claude/check.py: own-pin-b7dd451 72bc035 (~/work/mishmeret-own-pin-b7dd451),
  READY TO LAND (V49); lands after the verifier's live pi case ends (its word), then the Board's server restarted.
- At pi piece 2's own-pin move (its plan's condition 8): this config's `claude_projects` becomes `transcripts`
  {claude, pi} in that same commit. `"opus"` in the architect's agent file is a fuzzy pi pattern (V45 NOTE 2): Bedrock credentials would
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
