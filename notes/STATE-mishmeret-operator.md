# mishmeret-operator - current state

Rewritten in place when it changes and at the end of a session; the log is `notes/LOG-mishmeret-operator.md`, by item.

## Now (2026-12-02 23:27)

- origin main c8558df: pushed by the reviewer in this pane (#12 A covered 1cfb320..3d3067d; their push took the two
  landings after it), read back by fetch. main ahead of it by this state's commit alone.
- Mishmeret's own pin: 8f6ee49 (main 7fea664, Board #3 A); the `on_call` lines in the config since 28f6824, the watch
  installed (launchd: com.mishmeret.agents-watch). Since 8f6ee49 main's only code is 2cfa795 (the OPTIONAL favicon,
  no config change); the reviewer: no bump now (O04). The Board's server runs it, restarted after 39407a7.
- land.py's release of main's hold (#7): mishmeret-verifier's build verdict VERIFIED, LANDED-READY at
  builder-land-release 4a6d6ee (notes/reviews/land-release-2026-12-02.md, main 046d089); its landing is the builder's.
  Its LOW 1: Mishmeret's own roles run land.py from the pin 8f6ee49, so the fix reaches them only with a pin bump past
  its landing - Girsa's alike (its operator to be told what the landing brings).
- Girsa, its config read 2026-12-02 (O04): pins fb81b3d and names Mishmeret in `projects`; Mishmeret's names Girsa.
- Pins made through c8558df. Board: no item of this role open.
- Worktrees besides the pins: the main clone and the three roles' (architect, builder, verifier).
- Disposable, made 2026-12-02 (O02-O05's scratchpad files), in git or on the Board: delete at the first finish of a
  later day.

## Waits on the reviewer (asked in this pane, O05)

1. The order of the builder's pieces after #7: #10 (open -t, routed as message #12), #11 (A "After #7"), the no-tmux
   plan (#6), and Girsa's message #10 (mishmeret-review, Girsa's #346 A) - its WHETHER as well as its WHEN. The
   builder's order until told: #7, then #11. The answer goes to mishmeret-builder.
2. The turn of two pieces sent on the reviewer's word in this pane (O05): the guard refusing dangerous `open` forms
   ("refuse dang opens"; design sent to mishmeret-architect as Board message #13, the build the builder's after it),
   and the Board's `#item-N` links, which the page does not follow (bug sent to mishmeret-builder as message #14).
3. Whether a landing should wake the operator (the watch counts no landing as its work, O05): the builder's code.

## Next

1. At each landing: the new head's pin at once, then the push put to the reviewer on the Board, with its link.
2. At #7's landing: tell girsa-operator what it brings and that Girsa's bump must pass its commit (LOW 1); Mishmeret's
   own pin moved from 8f6ee49 on the reviewer's word (the mishmeret-push-and-pin skill).
3. The reviewer's answers above, each to its role.
