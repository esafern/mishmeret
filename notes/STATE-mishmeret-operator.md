# mishmeret-operator - current state

Rewritten in place when it changes and at the end of a session; the log is `notes/LOG-mishmeret-operator.md`, by item.

## Now (2026-12-02 23:49)

- origin main c8558df (the reviewer's push, read back by fetch). main 7dd43bb is 11 ahead, not pushed: the land.py
  release fix (code e89683b) and its notes, the own pin's move (3eec6b8), the verifier's and the architect's notes.
  #13 A covered the push to 1a8418b; the pin's commit is to be put to the reviewer for its own push. My `git push` is
  refused by Claude Code's auto-mode permission check: the reviewer runs it (`! git -C ~/work/mishmeret push origin
  main`) or allows it.
- Mishmeret's own pin: cdbbcdc (main 3eec6b8, #13 A; VERIFIED ready to land by mishmeret-verifier, message #16; gate 248
  and 248). It brings land.py's release fix and the OPTIONAL favicon; no config key. A role's worktree branched before
  it runs 8f6ee49 until its next landing's rebase. The Board's server restarted after it (pid 66073, 23:49).
- Girsa pins fb81b3d; girsa-operator told what e89683b brings (Girsa's #4241; no config key).
- Pins made through 7dd43bb. Board: no item of this role open.
- Worktrees besides the pins: the main clone and the three roles' (architect, builder, verifier).
- Disposable, made 2026-12-02 (O02-O05's scratchpad files), in git or on the Board: delete at the first finish of a
  later day.

## The builder's order (the reviewer, O05)

#11 (the tab icon's changing address, at the verifier: plan READY ONCE REVISED), then Girsa's mishmeret-review
("review-skill after 11"; message #17, Girsa's #4246). Not yet placed: #10 (open -t, message #12), the #item-N links
(message #14), the guard's refusal of dangerous opens (designed: notes/design/guard-open-2026-12-02.md, main 77c8af3;
its condition 7 - launchctl, crontab, at - the reviewer's), no-tmux (#6). A landing does not wake the operator ("no").

## Next

1. At each landing: the new head's pin at once, then the push put to the reviewer.
2. The reviewer's turn for the unplaced pieces, and condition 7, each sent to mishmeret-builder.
3. At #11's landing: girsa-operator told what it brings (board_server.py; Girsa's tab shows its icon only after its
   bump and its Board's restart); Mishmeret's own pin past it on the reviewer's word.
