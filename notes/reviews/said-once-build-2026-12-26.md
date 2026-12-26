# An old text sent or committed as new is refused: READY TO LAND

mishmeret-verifier, 2026-12-26. Branch builder-said-once at 827199af43ad3dbd8ecf8570ed5e33507412451c (#2797), one commit on main
a6a1a187: A and B of notes/PLAN-ACTION-JOURNAL.md, the reviewer's Board #202 A.

**Verdict: READY TO LAND.** Nothing blocks it. One MEDIUM is for the next branch, #203's, where this refusal would silence the message
that the piece is for; two notes and two nits.

## The case, run

- THE TEN SENDS OF THE RECORD, given again to the command line (real.py), each on a copy of its Board as it stood just before: the head
  refuses each, exit 2, nothing written, and names the earlier message; main writes each. A refusal took 0.13 to 0.39 s.
- THE WHOLE RECORD, my own count by board._message (said_mine.py): 15,431 messages of the three Boards, the same ten refused, no other.
  No typed verdict repeats an old text.
- THE COMMITS (commits.py): 10,468 of the first project's main and 2,721 of ours; 10 and 2 have the message of one of the 200 before.
- `land.py commit` BY ITS OWN COMMAND, as this role, in a worktree of a scratch clone (live.py): the message file not written again is
  refused, exit 2, nothing staged, also with another commit between; the same edit under a new message goes in. git had folded the
  file's blank lines and cut its last spaces, and the message was still known.

## What the request asked

1. THE TWO COMPARISONS: right, each for its record. git changes the space of a message; the Board keeps it.
2. THE HAND: small enough. RUN (once.py): the hand of a6a1a187 answers the head's `send` "got an unexpected keyword argument 'once' -
   the hand runs main's Mishmeret: take main", exit 2, nothing written. After the config named the new pin the refusals went on for
   22 s, then `send` went through. The other way, the new hand and an older board.py: sent as before, and not asked. One role has a door,
   and it has the new board.py only once its own tree has the new pin. NOTE 1 is the longer case.
3. THE CHANGED TESTS: they ask what they asked. The 810 names of main are all there, and one more.
- WHAT WAS NOT CHECKED, two real processes at once: eight `send` processes of one text started together, 15 times: one row each time,
  the other seven refused.
- A HOOK'S FIXED WORDS: board_hook.tell_operator called twice for one resume and twice for one stop: four rows.

## MEDIUM, for #203's branch: a job's last message is refused the second time

PLAN-TIMEOUT-MANAGER.md's C ends a job's line with `board.py send --role R --to R --self --text-file end.txt`. The next run of that job
sends the same words. RUN on this build with the own-role refusal taken out, as C will (selfsend.py): the first is written, the second
is exit 2, "nothing was sent". The refusal goes to a shell that nobody reads, so the job ends unheard, the very case C is for. It
does no harm in this branch, where a message to one's own role is refused anyway. The mend is C's: `--self` passes `once`, as a typed
verdict does; and its test sends one text twice.

## Notes

1. A new pin that fails `hand.py --check` leaves the old hand in place, and the operator is told. Until it is mended, a role with a door
   and the new pin can send nothing. That is so of any new field of the hand's, and it is loud. Read in keep_up, not run.
2. An old text passes B when `--because` gives it words that the first commit had not (run: it was committed). With land.py's own
   lines taken off, the two mains have no pair more than the twelve. Not to be built.

## Nits

1. tests/test_board.py: `STRIP = """` has become `STRIP ="""`, a line that this piece has no part in.
2. For another project's role the refusal says "this is message #7 ... to b-operator", and #7 is on that project's Board. Whoever asks
   `board.py show 7` here reads another message.

## The rest

- THE ROWS, run again: said-once's 13 and the three re-pointed (s20, b4, b5), 16 RED, each at its own rule's line.
- THE SUITE on a copy at this commit, through the machine's slots, a file at a time: 30 files, 811 passed, none skipped.
- R5: nothing on main compares a message's text with an earlier one. `git log`'s `%B` is read in one other place, for one commit.
- THE PARTS (R64): A, B, the tests of the plan's section 7, REFERENCE.md, the rows, the manifest: all in the diff. The words "resumes
  of one second session, each told" are tested by board.send twice; the hook itself I ran, above.
- Net code: board.py +15, land.py +6.

NOT CHECKED: a role run by pi sending an old text; the number of stored rows, 1,913, though the suite's own test finds each once; the
two mains' commits as their branches stood, since the count reads main's order.
