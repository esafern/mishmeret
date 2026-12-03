# mishmeret-operator - current state

Rewritten in place when it changes and at the end of a session; the log is `notes/LOG-mishmeret-operator.md`, by item.

## Now (2026-12-03 08:23)

- origin main c8558df (fetched 08:10). main is 31 ahead plus this state's commit, each scanned by lane_check (O05).
  #14 A (08:09:58) is the reviewer's word to push; my `git push` is refused by Claude Code's auto-mode permission
  check, so the reviewer runs it (`! git -C ~/work/mishmeret push origin main`), read back by fetch after.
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

#11 landed; now mishmeret-review (its first part landed, 6c22d2a). Not yet placed: #10 (open -t, message #12), the
#item-N links (message #14), the guard's refusal of dangerous opens (notes/design/guard-open-2026-12-02.md, 77c8af3;
its condition 7 the reviewer's), no-tmux (#6). A landing does not wake the operator ("no").

## Next

1. The push, the reviewer's to run on #14 A; read back by fetch.
2. At each landing: the new head's pin at once; girsa-operator told what it brings.
3. The reviewer's turn for the unplaced pieces, and condition 7, each sent to mishmeret-builder.
