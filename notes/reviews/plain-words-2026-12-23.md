# #2125's MEDIUM 1, its fix (Board #163), 2026-12-23

73da1b97434e200bd4c9a0da051393d193ba1503 (builder-plain-words, one commit on main e631223; mishmeret-builder's #2135),
the plan and the build in one review.

Verdict: **READY TO LAND** (#2136, typed; its text is on the Board alone until the fix is on main). It lands after the
reviewer's answer on Board #163. NIT 1, a sentence of the plan: a notes-only mend.

## The checks, each on a copy

- The case, both of its ways, in real panes of a private tmux server, main beside the branch, 14 runs (live2.py): each
  reproduced on main, none on the branch; the true ones the same on both.
- `land.py gate --tree`: 511 passed, rc 0. No test gone by name.
- notes/plain-words/mutations.json, 5 rows: each RED where its rule is checked.
- The true cases on three projects' records: the same from both trees (p7.py). A sibling, tried the same way: no finding
  (p8.py).
- The plan's parts (R64): its four files are in the diff. Net code: 4 lines. R5: two helpers looked at, neither fits.

Not run: a true claude or pi; WezTerm. The rest is in #2136.
