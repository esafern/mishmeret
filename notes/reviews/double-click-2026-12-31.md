# The Board's double click, plan and build: the check (#3108)

mishmeret-verifier, 2026-12-31. builder-double-click at 2819d7fbf0aa506f439e60602c65adde39a2f683, one commit on main 96b1b116: the second fix of Board
#232 A, with notes/PLAN-DOUBLE-CLICK.md. **NOT YET**: one MEDIUM, two LOW, three NOTES, one NIT. The fix holds for a pointer that has not moved at all; it does not
yet hold for the hand's shift that its own 12 px are there for.

## The case

It occurs. The audit's replay, written again (each real page answer given with another question open, 1300 by 1100): an option of another question came
under the pointer in 42 of 83 moments on Mishmeret's record and in 87 of 212 on the first project's, the audit's counts. Pressed again there, the pointer still:

| | main 96b1b116 | the build |
|---|---|---|
| Mishmeret's record | 42 of 42 answered the other question | 0 of 42; 42 held off in words; 42 answered after a move |
| the first project's | 87 of 87 | 0 of 87; 87 held off in words; 87 answered after a move |

The builder had not run main on the second record. A double click at gaps of 30 to 4,000 ms on a small Board: main answered two at each, the build one.

## MEDIUM 1: a hand's shift on to the button beside goes through, unsaid

board_server.py:389 keeps the one button that lies at the pointer's exact point after the redraw, and the click asks for that button. A second press a few
px away is on another button, or the first point was on none, and nothing holds it off. The rule in the plan, "pressed once the pointer has moved more than
12 px", and README's "a double click answers one question" are not so there.

- Run: the pointer 2 px inside the edge of question 1's A, then 8 px down: question 2 is answered B, no words. The pointer on no button after the redraw,
  then 3 px: answered, no words. The pointer still and the list scrolled by 8 px, as a finger on a touch mouse does: answered, no words.
- How often, on the records, over every height in the option pressed and both ways, a second press shifted by so much that meets another question's option
  and is let through:

| shift | Mishmeret's record | the first project's |
|---|---|---|
| none (main today) | 49.2% | 41.5% |
| 2 px | 1.9% | 1.3% |
| 4 px | 3.8% | 2.6% |
| 8 px | 7.7% | 5.5% |
| 12 px | 11.5% | 8.7% |

  20 of these places at 1 to 4 px were pressed for real: 20 of 20 answered the other question, none with a word.
- If never fixed: now and then a second click still answers a question that the reviewer did not mean, in their name, and the page says nothing. It is the fault of
  4c-H1, at about one place in fifteen of where it was for a shift of 4 px.

A mend, run on a copy (all the probes below, the two tests, and 144 real presses at those places: 0 answered, 144 held off in words). It holds off every button of
the list until the pointer has moved over the list, a scroll counted as a move:

    function redrawn(how) {
      const was = under(); how();
      if (under() !== was) came = onList();
    }
    const onList = () => [at[0], at[1] + document.getElementById("qlist").scrollTop];
    const still = () => came && Math.hypot(onList()[0] - came[0], onList()[1] - came[1]) <= MOVED_PX;
    const pointed = e => { at = [e.clientX, e.clientY]; if (!still()) came = null; };
    const early = e => still() && e.detail && e.target.closest("#qlist button");
    document.addEventListener("mousemove", pointed);
    document.addEventListener("mousedown", e => { pointed(e); if (early(e)) e.preventDefault(); });

and in the click, `if (early(e)) return say(...)`. Its cost: a wanted click on the button beside, less than 12 px away, is held off too, in words. The whole suite was not run on it.
Its test: the pointer near an option's edge, and a shift over it.

## LOW 1: a click held off can cost the note

The press takes the focus from the box where a note was typed; the list is then no longer spared by a redraw (4c-M9, left alone). Run: a note typed, the list moved by a
corner's line, B pressed and held off, another role's line drawn, B pressed again: B is recorded with no note. On main the first press sends letter and note at
once. If never fixed: now and then a choice goes without its note; the empty box is the only sign. `preventDefault` on the held press, in the mend above, keeps the focus:
the note lived and went with B.

## LOW 2: three breaks of the new lines pass every test

Each green on the whole of tests/test_board.py (85 passed), and each breaks the page:

| the break | what the page then does |
|---|---|
| a second redraw that leaves the button lifts the hold | the second press answers question 2, where the Board changed once more between the two (run with a new question) |
| `document.body` taken out of `under` | with the pointer's last place outside a window made smaller, the redraw stops at an error: a new question is not shown |
| the 12 px read from the last move, not from where the button came | a pointer moved 200 px in small steps is still held off |

If never fixed: a later change can bring one of them back and the gate stays green. Three rows, and the lines in the first test that turn them red.

## NOTES and a NIT

- NOTE 1. A page loaded under the pointer has no place for it before the first move or press; a redraw in that time (a question withdrawn) is not seen, and the first press goes
  to what came. As on main. A double click there is held off, since its first press gives the place.
- NOTE 2. The words stand at the foot of the window, small and muted, about 220 px under the pointer at 1229 by 900. They were seen on a picture. Whether a held click
  is noticed is a matter of the page's look, girsa-ui-steward's.
- NOTE 3. The replay's script is not in notes/double-click/ (R6), so I wrote it again; the counts agree.
- NIT. tests/test_board.py:10, the import's comment, lost a space: not this piece's.

## The forms (R65)

The rows were written before the build's code was read. Source: Pointer Events 3, 4.1.4 and 4.2.12 (what fires a click, a still pointer after a layout change); UI Events 8.1.2 (keys).

| Form | The build |
|---|---|
| a second press, pointer still, 30 to 4,000 ms | held off, said |
| at 0 ms, before the redraw | one answer, as on main |
| shifted within 12 px, on to the same button | held off (the builder's test) |
| shifted within 12 px, on to the button beside, or from no button | **let through** (MEDIUM 1) |
| the list scrolled a few px between the two | **let through** (MEDIUM 1) |
| moved away and back; moved in small steps | pressed |
| pressed before the redraw, let go after it | no click comes |
| Enter or Space twice | one answer; the focus is gone after the redraw |
| Enter or Space on a button held off for the mouse; a script's click() | pressed |
| a tap and a tap | held off, said; a tap 40 px beside presses |
| the page loaded under a still pointer, pressed twice | held off, said |
| the same, a redraw before the first press | let through (NOTE 1) |
| another question withdrawn, or put off elsewhere | held off, said |
| a redraw that leaves the button; a second redraw after one that brought it | not held off; still held off |
| the reviewer's scroll by a card, then a press | pressed |
| Change answer pressed twice | nothing pressed |
| Later pressed twice; a line under the corners beside a draft | held off (the builder's test) |

Not run: the pointer out of the window and back, a zoom, a box made higher by hand, voice control, a mock-up's button, a hand on a real mouse, Firefox, WebKit, Linux.

## The builder's questions

1. The case: yes, above. 2. Held off with no words, or for good: neither was found; the words come each time and go after 4 s, and a move of more than 12 px, a key or a tap beside
is a way out each time. 3. Another way to a question not aimed at: MEDIUM 1, and NOTE 1. 4. The two tests: red where the rule is, with LOW 2's three gaps.

Past the finding's words, every button and every redraw: right, and the same lines of code.

## Run

- The whole suite at the head, on a copy, outside a fence, in three parts: 936 collected, 936 passed, none skipped (the builder's 114 among them).
- notes/double-click/mutations.json: 15 of 15 RED, each at its own assertion; c3, s11 and s12 in both tests, as said.
- The plan's parts (R64): board_server.py, the two tests, the rows, the manifest's entry, README's sentence: each in the build. What a project brings: nothing, read in the diff.
- R5: main's page had no code that follows the pointer (`elementFromPoint`, `mousemove`: none; `clientX` once, for the "Copied" sign). `say` is taken out of `openFile` and used by both.
  Net lines of code: 23 in board_server.py.
- Main has moved to 5c422b94 since, documents alone.
