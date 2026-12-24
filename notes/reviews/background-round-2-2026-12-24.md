# The build's check: the background roles' second round (Board #6)

20ad85adf05571ee69d61148fc4814a702895005 on builder-background-2, three commits from main f58d2690, 10 files, +216 -30
(mishmeret-builder's #2401): the six LOWs of background-build-2026-12-24.md, here. The round's one check.

Verdict: **READY TO LAND** (#2404). Two LOWs and three NOTES, none blocking: on both points main does worse, and no
project has the key. The LOWs are due before the first project turns it on.

## What was run

- The suite on a clone, in three parts at once: 106 + 182 + 369 = 657 passed, the number collected.
- The 45 rows of notes/background/mutations.json, each alone, its selection green first: 45 RED.
- 18 real drafts, each typed into a fresh Claude Code session (Haiku, no turn) and not sent; read by `visit` and
  `words`, then shown in a pane of a private tmux server to see what stood there. 14 read right, 4 wrong: LOW 1.
- Four whole night runs on the suite's stubs, a step between each two passes: LOW 2, NOTE 1.
- The lane check without --because: the drill's manifest.json alone. The merge with main e9dae3f8: clean. No test gone
  by name.
- Kept in `.night/verifier-keep/bg2/`: prompts3.py, blank.py, atwork.py, ends.py, tryfix.py, test_zz_night.py.

## LOW 1 - a draft whose first line is blank is read as an empty prompt

`standing` ends at the end of the mark's line. A blank line and then words, by option-Enter or a paste that starts with
a newline, is drawn as the mark, `\r ESC[2C ESC[1B second line`: nothing stands on the mark's own line. On one real
session `visit` typed its line there, and the session was sent the draft with the line at its end. agents.sh's
in_prompt reads the same draft in a pane as empty.
On the record: of 4,328 messages in both projects' kept transcripts that end in a line the watch typed, none has a
draft before it.
If never fixed: the reviewer's half-written text is sent to a role, the ring's words at its end.
A fix, run: the box is read, from the last mark to the rule drawn under it. The 15 real draws that hold a prompt then
all read right; 16 looks at two sessions at work read no words where none stood; every test of test_background.py
passes, and 123 of the other files that run agents.sh, chosen by name. Its limit: a redraw that draws no rule after the
mark is still read by the mark's line alone.
Read right as built: a letter, a slash, @, Hebrew, a long wrapped line, two lines, a paste's placeholder, the cursor on
the first letter; spaces alone and the dim suggestion, as empty. Shell mode and a draft of sixty lines draw no mark:
nothing is typed.

## LOW 2 - at the plan's limit, a role left open is taken off the night's count twice

A role left open is not counted (agents-morning.sh:465), and the limit's branch takes one off all the same (:529). The
new `ask_in` makes "left open, not yet sent its command" an ordinary state. Run: one role left open for its words,
another busy, the 7-day window at 100% after the first pass. The run ended at its second pass, the other still busy,
and went on to `claude update`.
If never fixed: on such a night the run ends while a role is at work, and that role is neither closed nor named.
A fix, run: `[ -e "$NIGHT/$r.left" ] ||` before that subtraction; the run then waited for the other role. :513, the
pane not found, has the same line; not run.
The rest of the count is right: words at two passes, typed at the third, the role waited for again and counted once.

## NOTES

1. "Tried again next pass" (ask_in's comment) holds for the finish command alone. Words that stand at the ask to report
   back leave the role open for good: the land-sent branch (:467) passes it by. Run: the words gone two passes later,
   the ask never typed. Safe, and said; the comment is wrong.
2. "Dim at the start is a suggestion" now stands twice, in `words` and in in_prompt: LOW 1 is fixed in both or stays in
   one.
3. Launchd's own job, tried by the builder with two placeholder roles, was read and not run again here.

## The plan's parts (R64)

LOWs 1 to 6, the night run's typing over words, and the first review's NOTES in REFERENCE: each in the diff. Owed before
any project's key: #181 A, the guard and another role's background session.

## Size (R54)

mishmeret/: +44 -11. R5's search: in_prompt is the one other reader of a prompt (NOTE 2).
