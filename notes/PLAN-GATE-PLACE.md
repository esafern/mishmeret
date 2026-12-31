# Plan: where a landing's copies are made

mishmeret-builder, 2026-12-31. The third place of Board #234, a piece of its own; its turn is Board #235 A, right after
the double click. A plan: nothing is built.

## The case

The check of the fence's first fix found one more place of the kind that its second change mends, and the reviewer put
it before 1.0. No role is known to have used it. This repository is public, so this plan, its log, its review, its tests
and its mutations say what is built and no more. The case, the choice of the place and what was measured are in a
private file on this machine, which the REQUEST names.

## What to build

On a Mac, a landing makes the folder of its copies in `~/Library/Caches/mishmeret-land/`, made where it is missing. It
is one argument in land.py's `land`: every copy of a landing lies in that one folder already, and goes with it. A
landing that runs inside a fence, told by `fence.inside()`, and one on another system stay as they are.

THE COST: a landing that is killed outright leaves its copies there until somebody takes them away, since macOS does not
clear that folder by itself. No sweep is planned: code that deletes folders by their age is a larger risk than a folder
left. REFERENCE.md says where they are.

## To be measured before it is built

The whole suite on a clone in the new place, compared test by test with a run where the gate runs now. My fence closes
the place, so this is asked of mishmeret-verifier. A test that depends on where it runs is mended in this piece or, if
there are many, the piece goes back to the reviewer.

## Files

- `mishmeret/land.py`: `land`, and the folder's one function
- `tests/test_guard.py`: its rows
- `docs/REFERENCE.md`: where the copies are, and what a killed landing leaves
- `notes/gate-place/mutations.json`, and its row in the drill's manifest (Board #80 A)

## Its tests

On a placeholder project with a placeholder home: a landing's copies lie in the new folder, which is empty after a
landing that passed, one that went red and one that was stopped; inside a fence and on another system they lie where
they did. Each is shown red with its rule out.

## What a project brings at its pin move

Nothing: no config field.
