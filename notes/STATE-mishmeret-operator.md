# mishmeret-operator - current state

Rewritten in place when it changes and at the end of a session; the log is `notes/LOG-mishmeret-operator.md`, by item.

## Now (2026-12-03 13:44)

- origin main 5a97bb9: pushed by this role on the reviewer's "push" in this pane (68a286b..5a97bb9, 6 commits scanned,
  by the scanned sha), read back by fetch; the push before it 50cb561..68a286b the same way. Earlier pushes were the
  reviewer's own (`!`), after Claude Code's permission check refused mine. main ahead by this state's commit alone.
- Mishmeret's own pin: 93798aa (main ed1e149; the reviewer's "move pin", #16 withdrawn with it; mishmeret-verifier
  READY TO LAND, message #38; gates 251; the first land refused as main moved during the gate). It brings the fifth
  shipped skill, mishmeret-review, relinked by the watch at 13:42 (the verifier). The Board's server restarted after
  it. The verifier's brief points to mishmeret-review (68a286b, its transition sentence out at 699d96d).
- Girsa pins fb81b3d; girsa-operator told what each landing brings (Girsa's #4241 e89683b, #4264 ff15b11, #4292
  6c22d2a); its bump is its own.
- The citation normalizer pins 108599f: its pin moved to 6c22d2a or later, then `setup_project.py --write` again, then
  its two new files committed - its operator's steps on its reviewer's word (the builder's message #22); put to the
  reviewer.
- Pins made through 699d96d. Board: no item of this role open.
- Worktrees besides the pins: the main clone and the three roles' (architect, builder, verifier).
- Disposable, made 2026-12-02 (O02-O05's scratchpad files): delete at the first finish of a later day.

## The builder's order (the reviewer, O05)

ALL PENDING WORK HELD: the reviewer, "can we hold pending work here" (2026-12-03, the budget; it resets Sun 15:00) -
messages #41-#43 to the builder, verifier and architect: nothing new, what is in hand committed to its branch, work
resumes on the reviewer's word only. The citation normalizer's and Girsa's pin moves found ready from Mishmeret's side
(93798aa: each config loads, --tools rc 0), their steps their operators'; not sent.
The reviewer's order for after the hold (O05; message #32 to mishmeret-builder, #33 to mishmeret-architect):
1. mishmeret-review part 2: LANDED (code 2b5ec7a, bf26341), in Mishmeret's own pin 93798aa. Girsa told by the builder
   (Girsa's #4650).
2. Girsa's check wrapper, all three parts (#15 A in this pane; message #30, Girsa's #4648).
3. The push rules: Girsa's operator-push's general rules into mishmeret-push-and-pin ("fold in the push skills", "after
   check"; message #31). At its landing, girsa-operator told to cut its skill to Girsa's particulars.
4. The #item-N links (message #14) and 5. #10, open -t (message #12): "go" - their place after 3 is my reading, put to
   the reviewer.
6. The dangerous-open rule with condition 7 ("go do this last, with 7"; notes/design/guard-open-2026-12-02.md). At its
   landing, girsa-operator told: osascript refused whole (8 of its own uses on the record).
no-tmux (#6): HELD, "hold no-tmux - budget is low" (2026-12-03; the builder told). A landing does not wake the operator ("no").

## Next

1. Each push on the reviewer's word: scan, then by the scanned sha. Open with the reviewer: the citation normalizer's
   steps (its own operator's, on the reviewer's word).
2. At the check wrapper's landing: tell girsa-operator of the verifier's LOW 1 (notes/reviews/check-wrapper-2026-12-03.md,
   5a97bb9) - Girsa's bump past it needs a check shim of its own form unless the guard's fallback lands with it.
3. At each landing: the new head's pin at once; girsa-operator told what it brings.
