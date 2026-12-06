# mishmeret-operator - current state

Rewritten in place when it changes and at the end of a session; the log is `notes/LOG-mishmeret-operator.md`, by item.

## Now (2026-12-06 21:59, O07)

- THE HOLD IS LIFTED (the reviewer in this pane, 2026-12-06: "hold lifted"). Their answers in O07: the check wrapper's
  LOW 1 fixed first (one round back to mishmeret-verifier), then it lands; then the two new plans, pi first
  (notes/PLAN-PI-FIRST-CLASS.md, then notes/PLAN-UV-SUPPORT.md), each reviewed, approved on the Board, built; then the
  old order (below, 2-5). Sent as message #44 (builder) and #45 (architect: the design reading of both plans now).
- Committed on the reviewer's word: their README edit and another model's revision of PLAN-PI-FIRST-CLASS.md (0d9c7fa).
  1419fc6 (2026-12-04, plans and README) is the reviewer's own commit, not through land.py.
- origin main = main = 0d9c7fa: pushed 5a97bb9..0d9c7fa on the reviewer's "push when ready", by the scanned sha
  (lane_check --range origin/main..0d9c7fa, 12 paths, PASS), read back by fetch.
- Why only the operator started: it alone is `morning: true`; the builder, verifier (`with` the builder) and architect
  are on call, started by the watch for new work (a Board message, an answer). None came under the hold.
- A push by this role passes Claude Code's permission check when the reviewer has typed "push" in this pane; after a
  Board answer alone it was refused.
- Mishmeret's own pin: 93798aa (main ed1e149). The Board's server restarted after it (pid 12581).
- The check wrapper: VERIFIED, LANDED-READY at builder-check-wrapper 11a7996 (the branch at d2c6ae2); LOW 1 (214 of the
  first project's 5,202 taught lines do not parse) to be fixed first (notes/reviews/check-wrapper-2026-12-03.md).
- Girsa pins fb81b3d (its main tree and 5 worktrees; -web 84ea383). Its move to 93798aa found ready from Mishmeret's
  side; its steps girsa-operator's. Not sent the target pin.
- The citation normalizer (~/work/sefaria-citation-normalizer) pins 108599f. Its move to 93798aa found ready from
  Mishmeret's side (the widened foreign rule reaches ~/work/rav-shvat-blog, its cost unmeasured); its three steps - the
  pin, `setup_project.py --write` with its first setup's arguments, the two new files committed - are norm-operator's on
  the reviewer's word. Not sent.
- O06's watch bug: mishmeret/board.py:711 `_new_work` ignores the session's end (the log's O06); in message #44, its
  turn not set by the reviewer.
- `.pins/f26e3e9` is named by a short sha; every other pin by the full sha. Left as is.
- Pins made through 0d9c7fa. Board: no item of this role open.
- Worktrees besides the pins: the main clone and the three roles' (architect e815cbf, builder d2c6ae2 on
  builder-check-wrapper, verifier 93b77dd).

## The builder's order (the reviewer, O05 and O07; messages #30-#33, #44, #45)

1. The check wrapper: LOW 1 fixed, one round to the verifier, landed. At its landing: girsa-operator told what it
   brings, and the verifier's plan LOW 1 - Girsa's bump past it needs a check shim of its own form unless the guard's
   own fallback lands with it.
2. The two new plans, pi first, then uv: the architect's design reading (asked now), the verifier's plan check, the
   reviewer's approval on the Board, the build.
3. The push rules: Girsa's operator-push's general rules into mishmeret-push-and-pin (message #31). At its landing,
   girsa-operator told to cut its skill to Girsa's particulars.
4. The #item-N links (message #14), then #10, open -t (message #12).
5. The dangerous-open rule with condition 7 (notes/design/guard-open-2026-12-02.md). At its landing, girsa-operator
   told: osascript refused whole (8 of its own uses on the record).
no-tmux (#6): HELD. A landing does not wake the operator ("no").

## Next

1. At each landing: the new head's pin at once; girsa-operator told what it brings.
2. A push on the reviewer's word: scan, then by the scanned sha.
3. With the reviewer: the watch bug's turn; the normalizer's three steps; whether girsa-operator is sent 93798aa.
