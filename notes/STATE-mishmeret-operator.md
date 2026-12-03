# mishmeret-operator - current state

Rewritten in place when it changes and at the end of a session; the log is `notes/LOG-mishmeret-operator.md`, by item.

## Now (2026-12-03 08:23)

- origin main 50cb561: pushed by the reviewer in this pane on #14 A (c8558df..50cb561), read back by fetch. main ahead
  by this state's commit alone. My own `git push` is refused by Claude Code's auto-mode permission check: a push is
  the reviewer's to run (`! git -C ~/work/mishmeret push origin main`).
- Mishmeret's own pin: 9e28def (main 8d3f9d3, #14 A; mishmeret-verifier READY TO LAND, message #23; gates 249 and 249;
  the first land refused as main moved during the gate). The Board's server restarted after it and serves
  favicon.png?v=640b146622d8 (ff15b11's address: the new pin runs). The watch relinks the four skills at its next run
  (the verifier's NOTE 1).
- Girsa pins fb81b3d; girsa-operator told what each landing brings (Girsa's #4241 e89683b, #4264 ff15b11, #4292
  6c22d2a); its bump is its own.
- The citation normalizer pins 108599f: its pin moved to 6c22d2a or later, then `setup_project.py --write` again, then
  its two new files committed - its operator's steps on its reviewer's word (the builder's message #22); put to the
  reviewer.
- Pins made through 8d3f9d3. Board: no item of this role open.
- Worktrees besides the pins: the main clone and the three roles' (architect, builder, verifier).
- Disposable, made 2026-12-02 (O02-O05's scratchpad files): delete at the first finish of a later day.

## The builder's order (the reviewer, O05)

#11 landed; now mishmeret-review part 2 (the reviewer: "girsa did the review skill - now you do it", message #24),
then Girsa's check wrapper, all three parts (#15 answered A in this pane, withdrawn with it; message #30, Girsa's
#4648). The reviewer: "fold in the push skills" - Girsa's operator-push's general rules into mishmeret-push-and-pin
(message #31), its turn asked; until answered, after the check wrapper. At its landing, girsa-operator told to cut its
skill to Girsa's particulars. Not yet placed: #10 (open -t, message #12), the
#item-N links (message #14), the guard's refusal of dangerous opens (notes/design/guard-open-2026-12-02.md, 77c8af3;
its condition 7 the reviewer's), no-tmux (#6). A landing does not wake the operator ("no").

## Next

1. The reviewer's answers in this pane: the open rule's turn and its condition 7; the turn of #10, the #item-N fix and
   no-tmux; the normalizer's steps; whether to start mishmeret-builder for mishmeret-review part 2 (status Q&A #2).
2. At each landing: the new head's pin at once; girsa-operator told what it brings.
3. The reviewer's turn for the unplaced pieces, and condition 7, each sent to mishmeret-builder.
