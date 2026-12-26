# The action journal's plan (#445): READY ONCE REVISED

mishmeret-verifier, 2026-12-26. notes/PLAN-ACTION-JOURNAL.md at 63b50e19bc7f76e72d06e0a46871dbb01c052ab2 (#2784), branch
builder-action-journal, from main b1a47b59.

**Verdict: READY ONCE REVISED.** No journal: agreed, on a wider search than the plan's. The old texts sent as new are the
piece's real case, and the plan has their cause wrong and their number low. Two MEDIUMs, two LOWs, three notes; all words but
LOW 1 and LOW 2, which are for the build.

## The case, run again

- THE PLAN'S COUNTS HOLD, but for the thirteen (MEDIUM 1), from its scripts' kept output or run again: 46,588 outside acts, 4 of them cut; 1,245 in the background,
  39 with no notice of their end; 91 stops by the limit, 24 near an act; 23 killed and 12 resumed, none given again, the nearest
  killed one 518 s after its last act; ten messages refused by A over 15,405 on the three Boards, and nothing else.
- MY OWN SEARCH, with no list of verbs: 390,737 calls of every tool in 1,955 transcripts (Norm's 19 with them), each with no result
  or cut read. Two were landings by a script, both of 10-01, and I followed both (note 1): neither was done twice.
- IN OTHER WORDS, which the plan says it could not see: 14,521 live messages, which it did not search, with the Boards'. 1,882 pairs
  of the last message before a stop of its role and the first after it, to one receiver; the 64 alike by a quarter or more of
  the shorter were read. Each is new work in the form of the old; none is an act done again.

## MEDIUM 1: the old texts follow a stop, a compaction; and there are sixteen steps, not thirteen

The plan files them under "DONE AGAIN FOR ANOTHER REASON": a file "that was there already". Whose, and why the write was refused, it
does not say. In all sixteen the file was the session's own, written whole before A COMPACTION, and written again after it. Claude
Code no longer counts the file as read, so the write is refused. (In #12431's an edit came between; it did not help.)
- So #445's question has a yes: a role goes on after a stop, and its next step gives an old act again. No journal would have stopped
  one: each act was meant, and only its words were old.
- FOUR MORE, all on the first project's main, by its verifier: fec822f0f (12-21), c8be5f4a8 (12-23), 3390d54f7 and 95c3710dd (12-25).
  Each time the write of commit-msg.txt was refused, 1 to 9 s before a script, land_notes.sh, committed with it. stale_file.py looks
  for the file's name in the command, and it stands in the script. They are among the ten that the plan calls not traced and counts
  as B's cost.
- ONE LESS: 11539f157 is no case. It was committed at 10:35:12 with its own words, after a write that went through. The refused write
  came at 10:43, and the session's own check of the message's first line stopped the command: nothing was committed. The script took
  the sha from the log of the commit before, which that command printed.
- So: sixteen steps, 11 messages and ten commits, six of them on the first project's main. A stops ten of the 11, B nine of the ten
  (not 4cbab0b), 19 of 21 in all. Of the 12 pairs on the two mains six are such, and six are not: two are this role's own, meant,
  seconds apart; the other four I did not trace.
- IF NOT REVISED: the reviewer decides on a cause that is not the one, and on a rule that looks twice as costly as it is.

## MEDIUM 2: the reviewer is not told that the core's rule against it has not been tried

"When it did was not looked up": the first project has never had it. Its pin from 12-24 17:36 on, f58d2690, has no such line in
core.md, and its three late cases (10:08, 16:12 and 19:17 on 12-25) all ran on that pin. In Mishmeret, which has the rule since
6e180c00, there is no case after it, in under a day. The core is handed back whole at each compaction, the very moment this fault
begins, so the rule is well placed. Question 2 needs a third answer: wait, and count again once the first project's pin has the
rule. I would still build A and B: they are small, and ask nobody to remember.

## LOW 1, for the build: a typed verdict is its fields, not its text

A's key is the role, the receiver, `for` and the text. land.py reads a verdict's `verdict` and `head`, never its text. So a verdict
given at a new head, or given back at the same head after a NOT YET, in the same short words, would be refused, and the landing
would wait. None on the record, and none of the 11 was typed: let A pass a typed message. On a prototype five
verdict tests go red by it, two in tests/test_guard.py and three in tests/test_hand.py, and all five pass with that line.

## LOW 2, for the build: a hook sends too, and would lose its message in silence

board_hook.py's tell_operator calls `board.send` with fixed words, "ROLE-2 started (resume) - session abcdef01". The second resume of one
session has the same words. Run on the prototype: the first is told, the second raises, and main() catches a ValueError and returns.
No second session has a row on the Boards yet. Either the words carry the time, or A is asked for the command line's sends alone.

## Notes

1. The fourth cut call "was not traced"; it is now. The architect's landing of 10-01 19:24 UTC was cut before its merge; the resumed
   session rebased, ran the gate and merged: "Fast-forward", so for the first time. The one that the patterns miss, the steward's
   `bash .../land.sh` of 18:49 UTC, went the same way.
2. B must compare the message as it is committed: land.py adds "No test was run" and the reviewer's words to the file's text.
3. The table's rows that the plan ran, run again: as it says. `land.py land` and SendMessage: not run by me either.

## The prototype

A and B on a scratch copy: board.py +15 -6, land.py +4, so "about ten lines" is a little low. I ran 12 test
files, those that send or commit among them: 444 passed and nine failed. Five are LOW 1's. Three send one placeholder text more than
once, to be changed with the build: test_board.py's urgent message, test_pi_piece.py's words of a send, and test_hand.py's doors and
direct writes at once. The ninth is the stored rows' test, on a line that my edit moved. B turned none red.

## Not checked

- Of the 39 background acts with no notice, the 28 that the plan leaves; roles run by pi; acts on a server or in a browser.
- The other 1,818 pairs of messages: less alike than a quarter, not read.
- The nine limits of October whose next act began like the last: the plan's reading taken.
