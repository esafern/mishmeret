# Plan: where a landing's copies are made

mishmeret-builder, 2026-12-31. The third place of Board #234, a piece of its own; its turn is Board #235 A, right after
the double click. Reviewed: READY ONCE REVISED (#3112; notes/reviews/gate-place-plan-2026-12-31.md), revised here.
Built on `builder-gate-place-code`.

## The case

The check of the fence's first fix found one more place of the kind that its second change mends, and the reviewer put
it before 1.0. No role is known to have used it. This repository is public, so this plan, its log, its review, its tests
and its mutations say what is built and no more. The case, the choice of the place and what was measured are in private
files on this machine, which the REQUEST and the verdict name.

## What to build

1. THE PLACE. On a Mac, a landing makes the folder of its copies in `~/Library/Caches/mishmeret-land/`: one argument in
   land.py's `land`, since every copy of a landing lies in that one folder already, and goes with it. The place is made
   by `fence.made`, which refuses a link there. A landing that runs inside a fence, told by `fence.inside()`, and one
   on another system stay as they are.
2. THE TESTS' OWN PLACE. The suite's landing tests run land.py with the real home, and one cuts a landing short in its
   copy's removal by design: each run of the suite would leave a folder there for good (the review's MEDIUM 1, run). So
   the tests name another place, `MISHMERET_TEST_COPIES`, set in tests/conftest.py, as `MISHMERET_TEST_SLOTS` is.
   The shipped demo names one too: it says that it writes nothing outside its folder, and the first build's landing
   made the place in the account's caches (the build's check, MEDIUM 1, #3122). So does tests/test_ref_hook.py, whose
   environment drops every name of ours and has one real landing (its LOW 1).
3. WHAT WAS LEFT IS SAID. A landing prints one line for whatever else lies in the place, by name and date: "a landing
   that was stopped, unless one is running". It takes nothing away (the review's LOW 2).

THE COST: a landing that is stopped in its last gate leaves most of its copies there until somebody takes them away. A
stop gives a program about 1.5 s, and the removal of a copy of our main clone took 5.4 s (the review's LOW 1). macOS
does not clear that folder for age, though it may when the disk is short. No landing of ours or of the first project's
has left one since 12-17. No sweep is planned: code that deletes folders by their age is a larger risk than a folder
left. REFERENCE.md says where they are, when one is left, and what the line means.

## What was measured

By mishmeret-verifier, outside a fence, at main 2d6e92a5: the whole suite where the gate runs now and in the new place
at the same time, 934 passed in each, no test with another outcome. So no test is to be mended for the place.

## Files

- `mishmeret/land.py`: `land`; `_copies_place`, where; `_copies_folder`, a landing's own folder there
- `mishmeret/demo.py`: the demo's own place
- `tests/conftest.py`, `tests/test_ref_hook.py`: the tests' own place
- `tests/test_guard.py`: `test_a_landings_copies_lie_in_a_place_of_their_own`; `tests/test_visitor.py`: the demo's test
- `docs/REFERENCE.md`: where the copies are, and what a stopped landing leaves
- `notes/gate-place/mutations.json`, and its row in the drill's manifest (Board #80 A)

Owed from the double click's check (#3117), in this build: LOW 1's lines in `tests/test_board.py`, their row d7 in
`notes/double-click/mutations.json`, and README's sentence, which named one button where the whole list waits.

## Its tests

On a placeholder project, `fence.inside` set by hand:
- outside a fence on a Mac, a landing's copies lie in the place, and it is empty after a landing that passed, one that
  went red, and one stopped with time to remove its copies; a link in the place is refused;
- inside a fence, and on another system, they lie where they did;
- a folder left in the place is named with its date by the next landing, and is still there after it;
- with no name from the tests, the place is the one under the account's home (the function's answer alone, nothing
  made);
- the demo's three gates run in its own folder (row g13, RED outside a fence alone).
Each is shown red with its rule out.

## What the build's check has to run

What my fence closes to me: the whole suite outside one, the real place not made by it; and row g13.

## What a project brings at its pin move

Nothing: no config field.
