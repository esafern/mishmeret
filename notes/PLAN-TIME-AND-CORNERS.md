# Plan: the time, the corner and the finish's summary (messages #68, #70 and #74)

mishmeret-operator's message #68, the reviewer's order in the operator's pane (2026-12-07): "we regularly bump up
against the guard for estimating time in notes... how can we avoid the re-work? guards are meant to be backstops, not
primary gates", then "yes go" to the operator's two parts. Its message #70, on the reviewer's "doc the gap ask for a
plan. it is import[ant] the roles report themselves b/c only they have first-hand knowledge"
(notes/GAP-BOARD-CORNERS-2026-12-07.md), "planned and built together" with #68. Both are one failure: a rule that holds
only if the session notices, at the moment, that it applies. Its message #74, on the reviewer's "when I run finish or
f+e the session prints a summary message and then clears and exits. add a delay - config, start with 2 min - so I can
read the summ. also, append the full summary to a role history file and add a link to the short summ on the board",
then "do the same for pi"; its turn "With #68 + #70".

## The case

THE TIME. The guard's own refusals on the record (a tool result that is the hook's refusal; Claude Code's and pi's
transcripts): Mishmeret 42 time refusals of 113 (27 a minute left as x, 15 a time ahead of the clock), Girsa 193 of
1,300 (83 and 110), from October to today. Mishmeret's Board, whose refusal rows began today: 8 of 23 (time-x 5,
time-ahead 3; mishmeret-architect 4, under pi; mishmeret-verifier 2; mishmeret-builder 1; mishmeret-operator 1).
Girsa's pre-commit time check is not in these counts. Each refusal is a turn rewritten. THE COUNTING RULE (V60 NOTE
5), item 7's too: every transcript line holding "refused by the role guard"; of its tool results (Claude Code's
tool_result, pi's toolResult), a text that is the hook's refusal - it starts "PreToolUse:", or with "refused by the
role guard", or names "hook error" in its first 400 characters, the refusal in those 400; a time refusal by its words
there ("leaves a minute as x", "is later than the clock", "typed ahead of the clock"). A command's output quoting a
refusal is not one. mishmeret-verifier's own rule (the hook's error results) counts 84 and 32 on Mishmeret: the
share agrees, 38% against 37%.
The cause: a session has no clock. It writes the last time it saw - a prompt's, a command's - or an estimate of when
the work will end. And the notes ask it for a time: every log's head says "a time from `date`" for each item, the four
briefs carry "a time is read from `date`", mishmeret-review's R10 the same.

THE CORNER. How old a role's corner was at the moments it should have been current, on each project's Board:

| at a ... | Mishmeret: n, median, over 2 h | Girsa: n, median, over 2 h |
|---|---|---|
| landing (land.py's release row) | 41, 0.4 h, 43.9% (18) | 1,188, 0.3 h, 11.0% (131) |
| finish (`board.py finished`'s row) | 22, 2.0 h, 54% | 438, 0.4 h, 11% |
| message sent | 62, 0.3 h, 33% | 5,276, 0.2 h, 5% |
| Board item asked | 31, 0.2 h, 19% | 375, 0.3 h, 10% |

(V60 LOW 1: the first draft's "landing" row was read at the finished rows, which `board.py finished` writes; the
landing's own row is land.py's release, added above. Over 8 h at a landing: Mishmeret 31%, Girsa 2%.)
Girsa's briefs name the moments (girsa-operator's: "after EVERY landing checked, finding sent or task finished";
each role's "A WAIT IS NOT IDLE ... `--state waiting-agent --waiting-for <role>`"); Mishmeret's four ask once, at the
start. Girsa's record shows the named moments work, unprompted, most of the time - and still 11% over two hours.

THE FINISH'S SUMMARY. A finish today: the session's last message ends with its closing sentence; the Stop hook
(finish_hook.py; a pi role's through pi_guard.ts, which runs the same hooks) starts `agents.sh --next`, which waits 2 s
and types /clear (a pi role: its extension closes it). The message is gone from the pane. The Board keeps only the
short summary the session wrote itself (`board.py finished`). On the record: Mishmeret 22 finishes over 7 days (3.1 a
day, 8 at most), Girsa 442 over 34 (13.0, 31 at most); the Board's summaries a median 1,069 and 1,665 characters; the
closing messages themselves (Claude Code's transcripts, ending "ready to clear." or "ready to clear and exit.") a
median 1,910 bytes on Mishmeret's 35 and 2,762 on Girsa's 606, the 90th percentile 2,883 and 3,680, the largest 6,017.

## What changes

THE TIME (#68)
1. NO CLOCK TIME WHERE ORDER IS WHAT MATTERS (the reviewer, 2026-10-13: "just the order of events"): each log's head -
   an item is its number and its date; a time only when copied from a record on screen (`date`'s output, a commit, a
   Board row, a next.log line). The four briefs' rule line and mishmeret-review's R10 say the same. The shipped
   skills and README where they ask for a time.
2. THE TIME HANDED IN: board_hook.py's UserPromptSubmit (which adds the budget notice) adds "Now: <date> <HH:MM>",
   read when the hook runs; a PostToolUse hook adds the same line as additional context at most once per 10 minutes of
   the session (its last line's time kept in the state folder, keyed by the session id - which a subagent shares, so
   a subagent's tool calls share its parent's 10 minutes; V60 NOTE 4). Measured on the last 7 days' main sessions (a
   20-token line): after every tool call 0.90% of Mishmeret's weighted spend (7,889 lines) and 1.02% of Girsa's; at
   most one per 10 minutes, 0.033% and 0.060% (mishmeret-verifier's re-run, each line's re-reads counted: 0.038% and
   0.063%; the 20 tokens are the line alone, Claude Code's framing unmeasured - at 40, under about 0.13%). A line up
   to 10 minutes old is behind the clock, never ahead of it, so a time copied from it is never refused.
   PI (V60 MEDIUM 1): pi_guard.ts's `input` handler runs UserPromptSubmit and drops what it returns - today a pi
   model sees neither this line nor the budget notice at a prompt; only PostToolUse's text reaches it (appended to the
   tool result). Now the handler keeps that text, and the `before_agent_start` handler (the run the prompt starts)
   returns it as a message of the extension's own (`customType` "mishmeret-hook", `display: false`). Read in pi
   1.8.0's code: `before_agent_start` may return a message (BeforeAgentStartEventResult), and convertToLlm
   (core/messages.js) hands a custom message to the model as a user message, displayed or not. The build measures it
   on pi 1.8.0: a prompt's run carries the line, in the session file and the request.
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

THE FINISH'S SUMMARY (#74) - both runners, since both finish through `agents.sh --next`.
8. THE PAUSE: `--next` waits `night.finish_pause` seconds (a config field, 120 when absent) after the night-run
   check and before /clear (a pi role: before its extension's close). It reads the prompt each second meanwhile:
   words typed there stand it down, as words before /clear do now (said, its Board row "words") - so typing in the
   pane holds it open. No key ends the pause early: none is readable without typing into the prompt. 0 is no pause.
   A PI ROLE (V60 NOTE 2): no screen read exists for pi, so its pause is a plain wait; words standing in its editor
   at the pause's end hold it open (its extension answers the close "words", as today) - words typed and sent within
   the pause start a turn, and the close is answered "busy". Said so in README.
9. NOT AT NIGHT: the night run closes a finished session itself (agents-morning.sh's close_in), and `--next` stands
   down while one is going - no one reads the pane then, so no pause there. The watch's finish (/done-and-out typed)
   ends in the session's own Stop hook, so it pauses like any finish by day.
10. THE PANE WAITS: the role's restart in that pane comes after the pause (its start_bounded ten minutes count from
   the start, so they are not touched); no other role's pane waits.
11. THE HISTORY: finish_hook.py appends the closing message, whole, to `<state_dir>/history/<role>.md` under a
   heading of its session and the date - not committed (a hook commits nothing, and main is the operator's), one
   file per role. Size: about 2-4 KB a finish, at Girsa's rate about 36 KB a day for the project, some 13 MB a year;
   no rotation in this piece. The Board's finished row carries the heading's anchor, and the page's Finished
   sessions list and the corner's "Just finished" link the short summary to it (a route of the Board's server that
   shows that section of the file, escaped as the page escapes a summary). ITS HOME (V60 NOTE 3): the hook reads the
   config of the tree its session started in, so for every role agents.sh starts (in the main clone) it is the main
   clone's `.night/history/` - ignored by git, served to 127.0.0.1 alone. A session started by hand in a worktree
   writes its worktree's `.night` instead, which the page does not read: a known limit, said in README.

## The reviewer's answers (on the Board)

- Board #32, part 2's PostToolUse line: "A - At most once per 10 minutes" (item 2 as written).
- Board #33, the briefs and logs, each role's own lane: "A - The builder, all four, in this piece" - given with
  --because at the commit and the landing.

## Not in this piece

- Writing a corner for a role (from its landing or its message): the reviewer's rule, the role's words.
- Girsa's briefs and logs: its own roles', at its pin's move; its corners are told through girsa-operator.
- The history file's rotation or trimming; a history for a session that ends without its closing sentence.

## Files

- `mishmeret/board_hook.py` (it runs already at UserPromptSubmit and at PostToolUse for every tool: no settings
  change), `mishmeret/pi_guard.ts` (a prompt's hook text kept and handed in at `before_agent_start`; tested by
  tests/test_pi_role.py with pi itself), `mishmeret/land.py`, `mishmeret/board.py`,
  `mishmeret/board_server.py`, `mishmeret/agents.sh` (the pause), `mishmeret/finish_hook.py` (the history),
  `mishmeret/config.py` (`night.finish_pause`, below); the four briefs, the logs' heads, mishmeret-review's and
  mishmeret-landing's SKILL.md, README.md; tests in tests/test_board.py, tests/test_sessions.py, tests/test_guard.py,
  tests/test_pi_role.py, tests/test_config.py and tests/conftest.py; this plan; `notes/time-corners/mutations.json`.

## As built

- Item 2: `board_hook.now_line`; the 10 minutes kept as `now_said` in the session's Board record. pi: as revised -
  the first request pi sends carries the line after the prompt, as a user message (test_pi_role.py, with pi 1.8.0).
- Item 5: `board.corner_reminder` (CORNER_STALE, 30 minutes); `board.py corner --role R --since T`, a read, is
  land.py's way to it after a landing. `wait` has no `--role`: it shows the session's own role's corner
  (config.session_role), none when the session has no role.
- Item 6: the corner's head already showed "reported N min ago"; what is new is its amber over two hours
  (OLD_CORNER_H), a running role's alone - a role not running shows how it ended instead.
- Item 8: the field is `night.finish_pause`, not "sessions.finish_pause": the config's sessions part has no dict of
  its own, and its knobs (`gap`) are `night`'s. Optional, so the pinned reader takes a config without it. The pause
  reads the prompt each second; words there are told with /clear's own sentence ("words are standing in its prompt").
  The night check runs again after the pause.
- Item 11: the history's heading is "## <date> <HH:MM> - session <id>"; the session id is the one the finished row
  already carries, so the row needs no new field. The server's route is `/history/<role>/<session>`, served as plain
  text - safer than escaping, since nothing in it is read as markup; 404 for anything else. A finish is kept at every
  closing sentence, a role with no pane too.
- Mutations: `notes/time-corners/mutations.json`, 20 rows (t1-t20) over board_hook.py, pi_guard.ts, board.py,
  land.py, board_server.py, agents.sh and finish_hook.py, each RED against the piece's seven new tests (mutate.py,
  baseline passed).
- The build's check (mishmeret-verifier, 605aacd): VERIFIED, LANDED-READY. NOTE 2 taken (item 8's field name). NOTE 1
  left open: a prompt's line does not restart the ten minutes (now_said is set at PostToolUse alone), so a prompt's
  first tool call repeats the line - one 20-token line per prompt more than item 2's measure; its fix is a round.
- V67 LOW 1 (mishmeret-verifier, after the landing): at a landing the corner's hint named `.claude/land.py status`,
  rc 2 - board.py names itself by MISHMERET_AS, which the shim sets to land.py's stand-in, and land.board runs
  board.py in land.py's process. Fixed in land.board: for the call, MISHMERET_AS is the Board's stand-in beside it,
  `.claude/board/board.py` (mishmeret_shim.py's layout), and land.py's again after, a fault's exit too. Every hint of
  board.main at a landing gains it, the release's too. Test
  `test_a_landings_board_hint_names_the_boards_stand_in_not_land_py`; `notes/time-corners/mutations-v67.json`,
  t21-t22, each RED (mutate.py, baseline passed). Suite 334 passed. A round, read by the verifier once.
