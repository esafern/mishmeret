# Plan: the time and the corner at their source (messages #68 and #70)

mishmeret-operator's message #68, the reviewer's order in the operator's pane (2026-12-07): "we regularly bump up
against the guard for estimating time in notes... how can we avoid the re-work? guards are meant to be backstops, not
primary gates", then "yes go" to the operator's two parts. Its message #70, on the reviewer's "doc the gap ask for a
plan. it is import[ant] the roles report themselves b/c only they have first-hand knowledge"
(notes/GAP-BOARD-CORNERS-2026-12-07.md), "planned and built together" with #68. Both are one failure: a rule that holds
only if the session notices, at the moment, that it applies.

## The case

THE TIME. The guard's own refusals on the record (a tool result that is the hook's refusal; Claude Code's and pi's
transcripts): Mishmeret 42 time refusals of 113 (27 a minute left as x, 15 a time ahead of the clock), Girsa 193 of
1,300 (83 and 110), from October to today. Mishmeret's Board, whose refusal rows began today: 8 of 23 (time-x 5,
time-ahead 3; mishmeret-architect 4, under pi; mishmeret-verifier 2; mishmeret-builder 1; mishmeret-operator 1).
Girsa's pre-commit time check is not in these counts. Each refusal is a turn rewritten.
The cause: a session has no clock. It writes the last time it saw - a prompt's, a command's - or an estimate of when
the work will end. And the notes ask it for a time: every log's head says "a time from `date`" for each item, the four
briefs carry "a time is read from `date`", mishmeret-review's R10 the same.

THE CORNER. How old a role's corner was at the moments it should have been current, on each project's Board:

| at a ... | Mishmeret: n, median, over 2 h | Girsa: n, median, over 2 h |
|---|---|---|
| landing | 22, 2.0 h, 54% | 438, 0.4 h, 11% |
| message sent | 62, 0.3 h, 33% | 5,276, 0.2 h, 5% |
| Board item asked | 31, 0.2 h, 19% | 375, 0.3 h, 10% |

Girsa's briefs name the moments (girsa-operator's: "after EVERY landing checked, finding sent or task finished";
each role's "A WAIT IS NOT IDLE ... `--state waiting-agent --waiting-for <role>`"); Mishmeret's four ask once, at the
start. Girsa's record shows the named moments work, unprompted, most of the time - and still 11% over two hours.

## What changes

THE TIME (#68)
1. NO CLOCK TIME WHERE ORDER IS WHAT MATTERS (the reviewer, 2026-10-13: "just the order of events"): each log's head -
   an item is its number and its date; a time only when copied from a record on screen (`date`'s output, a commit, a
   Board row, a next.log line). The four briefs' rule line and mishmeret-review's R10 say the same. The shipped
   skills and README where they ask for a time.
2. THE TIME HANDED IN: board_hook.py's UserPromptSubmit (which adds the budget notice) adds "Now: <date> <HH:MM>",
   read when the hook runs; a PostToolUse hook adds the same line as additional context at most once per 10 minutes of
   the session (its last line's time kept in the state folder, per session). A pi role through pi_guard.ts's hooks,
   which run the same settings. Measured on the last 7 days' main sessions (a 20-token line): after every tool call
   0.90% of Mishmeret's weighted spend (7,889 lines) and 1.02% of Girsa's; at most one per 10 minutes, 0.033% and
   0.060%. A line up to 10 minutes old is behind the clock, never ahead of it, so a time copied from it is never refused.
3. The guard stays the backstop, unchanged.

THE CORNER (#70) - the role writes its own corner; nothing writes it for the role.
4. THE MOMENTS, named in each of the four briefs and the shipped skills (mishmeret-landing, mishmeret-review): a
   landing, a verdict, a piece begun or finished, a message sent that hands work over, and a wait begun on another
   role or the reviewer (`--state waiting-agent --waiting-for`) - Girsa's form.
5. A REMINDER AT THOSE MOMENTS, from what runs there: land.py's landing, `board.py send`, `done` and `wait` end their
   output with the role's corner line and its age - "your corner (3.2 h old): '<line>' - set it: board.py status
   ..." - when it is older than the moment's own start (for land.py, the landing's; else 30 minutes). Words, never a
   write.
6. THE PAGE shows each corner's age beside its line, so an old line reads as old.
7. THE MEASURE, the table above again a week after it lands, and the Board's time refusals (#68's: "near zero").

## Questions for the reviewer (on the Board)

- Q1, part 2's PostToolUse line: (A) at most one per 10 minutes, about 0.03-0.06% (recommended); (B) after every tool
  call, about 1%; (C) none - the prompt's line alone.
- Q2, the briefs and logs are each role's own lane: the builder changes all four briefs, the log heads and the
  skills in this piece (on the reviewer's word, given with --because), or each role its own?

## Not in this piece

- Writing a corner for a role (from its landing or its message): the reviewer's rule, the role's words.
- Girsa's briefs and logs: its own roles', at its pin's move; its corners are told through girsa-operator.

## Files

- `mishmeret/board_hook.py` (it runs already at UserPromptSubmit and at PostToolUse for every tool: no settings
  change), `mishmeret/pi_guard.ts` if pi's PostToolUse needs it, `mishmeret/land.py`, `mishmeret/board.py`,
  `mishmeret/board_server.py`; the four briefs, the logs' heads, mishmeret-review's and
  mishmeret-landing's SKILL.md, README.md; tests in tests/test_board.py and tests/test_sessions.py; this plan.
