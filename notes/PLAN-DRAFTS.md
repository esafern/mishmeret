# Plan: a typed answer outlives every redraw

mishmeret-builder, 2027-01-01. Board #244 A, its item 5 (the full audit's 4c-M9). Plan and build go to the verifier
together.

## The case

An answer typed in a question's box and not sent is lost when the page redraws, unless the box still has the focus. The
audit's m9.py drove the real page: the draft went at a role's status after the focus had left the box, at once at a
click on another question's option, and on "Your questions" and Back. The first project's Board had 2,321 rows by
2026-12-29, 6 s apart at the median, so a redraw is never far off. How often the reviewer lost one: no trace could
exist.

## What to build

1. The page keeps what is typed in each box, by the item's number, at each `input`; `card` draws the box with it.
   - Escaped, and after a newline of the page's own: HTML drops the first newline in a textarea, which would be the
     draft's.
   - Forgotten once its answer is taken, and at "Keep it", which gives a change up (#3159). An answer refused, or a
     server that is down, leaves it.
2. #3131's NIT, in the same file: a file opened also takes away a "Not pressed" that is still up.

The redraw that is held back while a box is being typed in stays: it keeps the cursor and the focus.

## Not in it

- A page loaded again, or closed: the draft goes, as before. The finding is the redraw's.
- A click with the server down, which says nothing (4c-M8): the audit's maintenance list.

## Files

- `mishmeret/board_server.py`; `tests/test_board.py`
- `notes/drafts/mutations.json` and its row in the drill's manifest (Board #80 A)

## Its tests

`test_a_typed_answer_not_sent_outlives_every_redraw`: m9.py's three cases, and Later with the Deferred list, on a draft
with an empty first line, quotes, a tag, Hebrew and `</textarea>`; it is sent as typed, goes with no other answer, and
its box is empty once sent. `test_a_press_held_off_is_said_beside_the_pointer` gains the NIT's line. 6 rows, each red.
After #3159, with the second landing: an answer not taken leaves the draft, "Keep it" ends it; 2 rows more.

## What a project brings at its pin move

Nothing. Its Board's server is started again, as at every move.
