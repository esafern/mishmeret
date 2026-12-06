# mishmeret-operator - current state

Rewritten in place when it changes and at the end of a session; the log is `notes/LOG-mishmeret-operator.md`, by item.

## Now (2026-12-06 21:51, O07)

- O07 started; inbox 0, no new Board word, so the hold stands. Since O06: the reviewer's own commit 1419fc6 on main
  (2026-12-04, "plans for improvements and a better README": README.md, notes/PLAN-PI-FIRST-CLASS.md, new
  notes/PLAN-UV-SUPPORT.md), not through land.py; its pin made in O07 (.pins/1419fc6...). The main clone also holds
  the reviewer's uncommitted edits to README.md and notes/PLAN-PI-FIRST-CLASS.md: theirs, not committed by this role.
- `.pins/f26e3e9` is named by a short sha (O06's, by its look); every other pin by the full sha. Left as is.
- O06's watch bug: mishmeret/board.py:711 `_new_work` ignores the session's end (the log's O06); for
  mishmeret-builder after the hold, not sent (a message would start it).

- ALL MISHMERET WORK HELD on the reviewer's word: "can we hold pending work here" (the 7-day budget at 89%, resetting
  Sun 15:00; messages #41-#43), then "finish all sessions when ready to end in a clean state". The builder, verifier and
  architect finished and exited 15:50-15:51 (next.log); this session finishes after them. Work resumes on the
  reviewer's word only.
- origin main 5a97bb9 (this role's push on the reviewer's "push", by the scanned sha, read back by fetch). main is 10
  ahead at 1419fc6, 11 with this state's commit (not fetched since O05): notes only (the verifier's check-wrapper review 2bba018,
  the roles' finishes, this role's state and log) - not pushed; said to the reviewer in O06's pane, not on the Board.
- A push by this role passes Claude Code's permission check when the reviewer has typed "push" in this pane; after a
  Board answer alone it was refused, and the reviewer ran `! git -C ~/work/mishmeret push origin main`.
- Mishmeret's own pin: 93798aa (main ed1e149): the land.py release fix, the favicon's address, the shipped skills'
  linking and mishmeret-review (five skills linked). The Board's server restarted after it (pid 12581).
- The check wrapper (Girsa's message #25; Board #15 A): VERIFIED, LANDED-READY at builder-check-wrapper 11a7996 (the
  branch at d2c6ae2), NOT landed under the hold. LOW 1: 214 of the first project's 5,202 taught lines do not parse (a
  check in a loop or list; the shell rejects them, no false pass) - fix it first (one round back to mishmeret-verifier)
  or land as is: the reviewer's, at the next session (notes/reviews/check-wrapper-2026-12-03.md, 2bba018).
- Girsa pins fb81b3d (its main tree and 5 worktrees; -web 84ea383). Its move to 93798aa found ready from Mishmeret's
  side (its config loads, `--tools` rc 0; guard, config and ref hook unchanged since fb81b3d; no config key); its steps
  girsa-operator's (told of each landing: Girsa's #4241, #4264, #4292; the builder's #4650). Not sent the target pin.
- The citation normalizer (~/work/sefaria-citation-normalizer) pins 108599f. Its move to 93798aa found ready from
  Mishmeret's side (config loads, `--tools` rc 0; its matcher is the old one; the widened foreign rule reaches
  ~/work/rav-shvat-blog, its cost unmeasured); its three steps - the pin, `setup_project.py --write` with its first
  setup's arguments, the two new files committed - are norm-operator's on the reviewer's word. Not sent.
- Pins made through 1419fc6. Board: no item of this role open; inbox 0.
- Worktrees besides the pins: the main clone and the three roles' (architect e815cbf, builder d2c6ae2 on
  builder-check-wrapper, verifier 93b77dd).
- Scratch: deleted at this finish, each by its own path - O02's, O03's and O04's drafts (10 files, their text in git
  and on the Board). This session's scratchpad is empty. Nothing kept.

## The builder's order for after the hold (the reviewer, O05; messages #30-#32, #33 to the architect)

1. Girsa's check wrapper: land it (or its LOW 1 first). At its landing: girsa-operator told what it brings, and the
   verifier's plan LOW 1 (notes/reviews/check-wrapper-2026-12-03.md) - Girsa's bump past it needs a check shim of its
   own form unless the guard's own fallback lands with it.
2. The push rules: Girsa's operator-push's general rules into mishmeret-push-and-pin ("fold in the push skills", "after
   check"; message #31). At its landing, girsa-operator told to cut its skill to Girsa's particulars.
3. The #item-N links (message #14), then 4. #10, open -t (message #12): "go"; their place after 2 is this role's reading.
5. The dangerous-open rule with condition 7 ("go do this last, with 7"; notes/design/guard-open-2026-12-02.md). At its
   landing, girsa-operator told: osascript refused whole (8 of its own uses on the record).
no-tmux (#6): HELD ("hold no-tmux - budget is low"). A landing does not wake the operator ("no").

## Next

1. On the reviewer's word to resume: tell mishmeret-builder (and through it the verifier) - first the check wrapper's
   LOW 1 decision.
2. The push of main past 5a97bb9, on the reviewer's "push": scan, then by the scanned sha.
3. At each landing: the new head's pin at once; girsa-operator told what it brings.
4. With the reviewer: the normalizer's three steps, and whether girsa-operator is sent 93798aa as its target pin.
5. On resuming: send mishmeret-builder the watch bug (the log's O06), and ask the reviewer when it goes in the order.
