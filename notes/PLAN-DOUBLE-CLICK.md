# Plan: a second click never answers the next question

mishmeret-builder, 2026-12-31. The second of the three fixes of Board #232 A. Built on `builder-double-click` as the
prototype that the measures below were made on; plan and build go to the verifier together.

## The case

The full audit of 2026-12-30, 4c-H1 (HIGH, blocks 1.0): the reviewer clicks an option, the page redraws, and the next
question's option now lies under the pointer. A second click, the end of a double click or a slow one, answers that
question too. The page does not say so; the role gets an answer that the reviewer did not give, in the reviewer's name.

On the record: no such pair is known among the 697 page answers that the audit read. How often the layout allows it was
counted by replaying each real answer given with another question open: an option came under the pointer in 42 of 83
cases on Mishmeret's record and in 87 of 212 on the first project's (1300 by 1100; the audit's counts, both reproduced).

With it goes 7m-2: no test clicked an answer on the page, so an answer given to another question, a lost letter or
note, and a refusal unsaid all left every test green.

## What to build

THE RULE: a button of the list that a redraw brings under a pointer that has not moved is not pressed. The page says
"Not pressed: the page changed under the pointer. Move the pointer, then click.", in the line that says "Opened ...".
It is pressed once the pointer has moved more than 12 px from where it was.

- It reads no clock. The audit named two mends, both untested: a pause after the redraw, which a slower click passes,
  and the answered card kept in place, which changes the page's look. The cause is a button that came to the pointer,
  and the rule says that.
- It holds for each button of the list, not the options alone: Later pressed twice put off two questions.
- It holds for each redraw, not an answer's alone: a question withdrawn by its role moves the list too, and so does a
  line that comes under the corners while a draft is being typed, which put option A where B was.
- A redraw that leaves the same button under the pointer holds nothing off. A key's press is never held off: it goes to
  the button that holds the focus.

THE COST: whoever means to answer the next question without moving the pointer clicks, reads the line, moves and clicks
again. 12 px is a choice, not a measure: no record says how far a hand shifts between two clicks.

## What was measured

Real mouse events in headless Chromium, main's page against the prototype's.

- The replay above, a second press with the pointer still: main answered another question in 42 of 42 cases where an
  option came (Mishmeret's record), the prototype in 0 of 42, and in 0 of 87 on the first project's. After a move each
  of the 129 took its answer.
- Gaps on a small record, 0 to 3,000 ms: main answered two questions at 9 of 10, the prototype at none.
- Gaps of 80, 500, 1,000 and 2,000 ms on the first project's record (29 MB): main at 3 of 4, the prototype at none. On
  Mishmeret's: the prototype at none (main not run there).

## Not in it

- 4c-M9: a draft is lost when another question's option is clicked. Not named in #232. The new test types the draft
  again after such a click, and says nothing of it.
- 4c-M8, a click with the server gone says nothing; a changed answer that does not ring an idle role again.
- A second click before the redraw: it goes to the same question and is refused there, as before.
- A hand that moves more than 12 px between two clicks. A touch screen, where no pointer moves between two taps, is held
  to the same distance, untested. Firefox and WebKit: not run.

## Files

- `mishmeret/board_server.py`: the page's script alone
- `tests/test_board.py`: two tests
- `notes/double-click/mutations.json`, and its row in `.claude/skills/mutation-drill/manifest.json`
- `README.md`: one sentence, The Board

## Its tests

- `test_a_button_that_comes_to_a_still_pointer_is_not_pressed`: rows c1 to c7.
- `test_each_answer_goes_to_its_own_question_with_its_letter_and_note`, test 1 of the audit's V-7m: rows s7 to s19, the
  audit's own breaks under their numbers. Its S-step-18, an empty Send, is left out: the server refuses it and the page
  says so.

## What a project brings at its pin move

Nothing: no config field, no setting. A Board's server shows the new page once it is started again at the new pin.
