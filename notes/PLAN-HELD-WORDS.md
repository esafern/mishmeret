# Plan: "Not pressed" beside the pointer

mishmeret-builder, 2026-12-31. Board #237 A: after the fence's third place, before the new project's setup. The look is
girsa-ui-steward's (#3116). Built on `builder-held-words`; plan and build go to the verifier together, as the double
click's did.

## The case

A click that the double click's rule holds off (PLAN-DOUBLE-CLICK.md) does nothing, and the page says so at the foot of
the window, small and muted. girsa-ui-steward made two real clicks on an export of ebf7d881, the pointer still: the
words begin 338 px to the right of the pointer and 114 px under it at 1229x673, 655 and 280 px at 1864x1033, while the
option shows its hover ring as if it had taken the click. So the reviewer may think that the question is answered, and
see later that it is open. No answer is lost or given wrongly. How often: not counted; the rule is not on the live
Board yet.

## What to build

1. THE WORDS BESIDE THE POINTER, the same words, in an element of their own with `role="status"` ("Copied" has none, so
   its element would not have them read aloud):
   - 12 px to the right of the pointer, their lower edge 6 px above it: the top edge then lies about 26 px above it, as
     drawn, and words that wrap still do not cover the pointer;
   - inside the window: 4 px from its right edge at most, 90% wide at most and wrapped past that. The look asks for a left
     edge never under 4 px: the 90% gives it in any window over 180 px, so no line of code of its own;
   - `var(--ink)` on `var(--bg)`, a border of 1px `var(--line)`, padding 0 4px, 11.5px, `pointer-events: none`.
2. THEY GO at the move that lifts the hold, or after 4 s, whichever is first.
3. "Opened ..." stays at the foot of the window, and "Copied" as it is.

## Not in it

- A scroll that lifts the hold: the page hears no move of the pointer, so the words stay until the next one or the 4 s.
- When a click is held off, and its words: no change.

## Files

- `mishmeret/board_server.py`: the element, `#unpressed` (`#held` is the header's, who holds main), its style, where it is
  put (`sayUnpressed`), its end in `pointed`
- `tests/test_board.py`: `_press` reads the new element; one test
- `notes/held-words/mutations.json`, and its row in the drill's manifest (Board #80 A)
- `notes/double-click/mutations.json`: c1, d3 and d6 quote lines that this piece changes, and are pointed again

## Its test

`test_a_press_held_off_is_said_beside_the_pointer`, in headless Chromium on a scratch Board: the words' box lies beside
the pointer and within the window, at a press in the middle, one near the right edge, one in a window 400 px wide and one
at the top; their color is the ink's; a click on them is what lies under them; a move of 8 px leaves them, and the move
that lifts the hold takes them away, or 4 s do; the element is a status; "Opened ..." is said at the foot. Each is shown
red with its rule out, 13 rows. The double click's four tests and 24 rows are run again, since they read the words.

## After the build

girsa-ui-steward asked for the commit, to look at it in both themes at 1229x673 and 1864x1033.

## What a project brings at its pin move

Nothing.
