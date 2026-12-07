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
- LANDED: the check wrapper (0478db2), one live reader (20c487c), the pipe wording (a9f50b3), pi piece 1 (2736b71),
  pi piece 2 (a962226), #29 A, the push hole (885d3bf); #68, #70 and #74 (605aacd..8c009b0: the "Now:" line, corner
  reminders, a 120 s pause before a finish's close, <state_dir>/history/<role>.md linked from the Board).
- MISHMERET-ARCHITECT RUNS UNDER PI (6e9521a; "Go, billed per token": extra usage, not the plan), on call. `bash
  agents.sh ROLE` from this pane is refused (wezterm-live): start a role by a Board message or the page's Start.
- MISHMERET'S OWN PIN is 6db90fa (landed 20fcec9, V65, on the reviewer's "Move it now"; the Board's server restarted,
  pid 26538). A pi role takes pi_guard.ts at its next start.
- origin main 6db90fa (pushed on the reviewer's "Push now"). Girsa told: #29 and the pi pieces (Girsa's #5293), the push
  hole (#5359), #68/#70/#74 with 6db90fa as its move's commit (#5489); Girsa's briefs' "a time from date" is theirs.
- To Girsa's Board: `board.py send --to Girsa/<role>` (the config's `projects` key is "Girsa"; "girsa" is refused).
- The reviewer's ~/Downloads rule (read all; links and new files new-name only; no overwrite or retarget): "builder,
  after pi 2" - message #66; the operator's reading of its four parts not yet decided by the reviewer.
- The builder's queue: V67 LOW 1 (the corner hint), then the unsubmitted rings (#79: the watch's rings to Claude Code
  panes are typed without a working Enter, none of six submitted; "Next, after LOW 1"; its plan READY ONCE REVISED), then Girsa's --help request (#80 -> #81: usage_tokens.py and
  role_usage.py; "After the ring fix"; Girsa told), then ~/Downloads (#66). V67 LOW 1's fix LANDED 762247a (pinned); the own pin
  moves once, after #79 lands (the reviewer: "Wait, move once"), then Girsa's notice for both. Open: the verifier's NOTE 1 on #68 - a prompt's "Now:" line does not restart
  the ten minutes (about 20 tokens a prompt; its fix a round).
- `"opus"` in the architect's agent file is a fuzzy pi pattern (V45 NOTE 2): Bedrock credentials would change its
  provider.
- Pins made through 20fcec9. Board: no item of this role open.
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
