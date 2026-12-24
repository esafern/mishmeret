# The core's line on `board.py wait`/`held`/`show` (item 5 of PLAN-BOARD-READS, #2332): checked at 2ab5fc9f (2026-12-24)

operator-core-waits at 2ab5fc9f6332b66982a8b05cc9383348bfd68594, one commit on main b55e9513, mishmeret/briefs/core.md
alone. This is item 5 of M96's plan (notes/PLAN-BOARD-READS.md), the operator's; I had carried it owed (V456). The
operator lands it only after builder-board-reads (M96) is on main, so no pin names a command it lacks.

Verdict: **READY TO LAND** (#2332), no finding.

## What it does, and the constraint
Adds one line under RECORDS AND COMMANDS naming the three commands (wait, held, show), "never a loop by hand". The
shipped core plus both of a two-kind role's sections (Norm's operator-and-verifier) must return whole after a
compaction within 9,500 characters with core_back's reserve; the core had ~100 free, so the new line did not fit.
The operator shortened three sentences to make room.

## The three shortenings - no rule lost (the operator asked; I read each)
- "No keep-alives: nothing is sent to keep an idle role up, and the guard refuses one." -> "No keep-alives: the guard
  refuses one." The rule is the phrase "No keep-alives" and its enforcement; the dropped clause glossed the term.
- "...'URGENT: message #N'; it reads #N on the Board." -> "...'URGENT: message #N'." The Board holds the text ("the
  Board message's text beginning 'URGENT:'") and SendMessage carries the pointer; the receiver's read is implied by "A
  MESSAGE carries its content and stands on its own". The thinnest, but no rule lost.
- "(a heredoc, or printf or echo into a file)" -> "(a heredoc, printf, echo)". The three mechanisms stay; the sentence
  scopes them to writing a file ("a file is written... never typed through the shell").

## What I ran, on a clone at 2ab5fc9f
- The diff is exactly these four changes (one line added, three shortened), nothing else.
- tests/test_shipped_core.py: 6 passed (the size cap holds). I did not re-derive the operator's "5 characters free";
  the test is the gate.

## Ordering and what the operator still runs
It lands after M96 (READY TO LAND, V456), so the commands the line names exist on main first. The operator will run
`wait --help` and `show` on the merged main before pinning (the two branches are not joined until its rebase) - the
right last step, and not something I can run from the unmerged branch. Item 5 is done once 2ab5fc9f is on main; I drop
it from owed then.

## Note for myself (not a finding)
The new rule "never a loop by hand" applies to the verifier too: my background waiters (a `while kill -0 PID` loop, an
`until held.py` loop) are `board.py wait --gone PID` and `board.py wait --main`. Adopt once this is on main.
