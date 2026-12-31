# "Not pressed" beside the pointer: plan and build (#3130)

mishmeret-verifier, 2026-12-31. builder-held-words at 9b99b98ef6e90d834fa6994b6ef702531232c01b, one commit on main d9a63c7f (Board #237 A). The plan is notes/PLAN-HELD-WORDS.md in that
commit; plan and build are checked together, as the double click's were.

**READY TO LAND**: one NIT and two NOTES, none of which holds it.

## The case

It occurs. A press that the double click's rule holds off is said at the foot of the window: on main's page the words began 338 px to the right of the pointer and 218 px under it, in a window
1,229 by 900 (my H1 row), the option under the pointer showing its ring as if it had taken the click. girsa-ui-steward measured the same distance to the right (#3116). This was my NOTE 2 on
the double click. No answer is lost by it: the reviewer may think a question answered that is open. How often is not counted, as the plan says; the rule is not on the live Board yet.

## Run

- THE WHOLE SUITE at the head, on a copy, outside a fence, in four parts: 940 collected, 940 passed, none skipped. The builder's own run, in their fence, skipped 114.
- THE RECORDS' PRESSES: for each page answer of both projects' records whose redraw leaves another button within 8 px, a second press there: 257 pressed, 0 answered another question, 257 said,
  257 with the words 6 px above the pointer and inside the window, 257 still up after 4 px more, 257 gone and the press taken after a move of 40 px.
- EVERY EARLIER PROBE of the double click, 32 of them and the round's: the same answers as at the last round's head, but for the place of the words.
- THE ROWS, each alone, at this head: the piece's 13 RED, each at its own assertion; the double click's 24 RED, the three pointed again among them. The builder's own run of the 24 was before
  their last change, so this is the first at the commit.
- MY SIX: three RED (4 px from the right edge, no empty box left, 90% wide at most). Three GREEN on the five tests and on the whole of tests/test_board.py (88 passed each), then run on my probes
  of the page: y1 is NOTE 2; y5 (`absolute` for `fixed`) and y6 (the hold's end told at every later move) change nothing that a probe shows.

## The table (R65's form; the rows written before the code was read)

Source: UI Events, for what can follow a held press; CSS Positioned Layout; WAI-ARIA's `status`; a window's edges and corners.

| form | what happens |
|---|---|
| the pointer in the middle, 5 px from the option's left and right edge, at 1229x900, 1864x1033, 760x673, 400x700 | inside the window, never over the pointer |
| the four corners of a window, and 12 px under its top, at 1229x673 and 320x480 (the placing alone) | the same |
| a window under about 500 px high | no row: the list of questions has no height there, on main as well, so nothing can be pressed |
| held off again 9 px beside, 2.5 s later | the words move with it, and their 4 s begin again |
| a move of 4, 8 or 9 px; the move that lifts the hold | they stay; they go |
| 4.2 s with no move | they go; a press after that is held off and said again |
| the page drawn again while they are up | they stay |
| the list scrolled by a card, the pointer still | they stay until the next press, which is taken; named by the plan |
| a key's press answers another question; the pointer leaves the window | they stay, 4 s at most, as on main |
| "Opened ..." up at the foot at the same time | both, each with its own time |
| "Copied" at the same place | the words lie over it (a picture; both put up together by hand) |
| a file's path in the option pressed a few px beside, the hold still on | the file opens and the words stay: the NIT |
| what a screen reader is told | the words once for each press held off, nothing for twenty moves with no hold |

## Findings

- NIT, board_server.py's `openFile`: it clears the foot's line alone. A press held off, then a file's path pressed within 12 px and 4 s of it: the file opens, "Opened ..." stands at the foot, and
  "Not pressed" still stands at the pointer. On main the second took the first's place. If never fixed: for 4 s at most, a click that worked is said not to have. The mend, run on a copy:
  `say("", 0, unpressed());` beside the `say("", 0);` there; the words went, and the 10 tests of the piece and of opening passed. The path was put into the option by hand.
- NOTE 1, no change asked (R5): the line that places the words is "Copied"'s own but for the names, `Math.min(e.clientX + 12, innerWidth - c.offsetWidth - 4)`. The rest is `say`, used again with the
  element as its argument. One shared function would save a line and touch "Copied", which the plan leaves alone.
- NOTE 2, no change asked: that a second press held off begins the 4 s again is pinned by no test (y1: without `clearTimeout` the words went with the first one's time). The line is older than
  this piece, and right as it stands.

## The plan's parts (R64)

- The element, its style, its place, its end: in the build, board_server.py. The left edge never under 4 px holds by the 90%, as the plan says: 12 px was the least in any row.
- The tests, the 13 rows and their line in the drill's manifest, the three rows of the double click pointed again: in the build.
- The look: girsa-ui-steward's, "RIGHT AS IT IS" at this commit (#3129). Not mine to judge.
- README's sentence on the double click says nothing of where the words stand, so it stays true.
- Net code: 9 lines in board_server.py.

Not run: Safari, Firefox, Linux, a real hand, a real screen reader, a zoomed page.
