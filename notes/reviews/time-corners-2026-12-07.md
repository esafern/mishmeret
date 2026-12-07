# Review: the time, the corner and the finish's summary (notes/PLAN-TIME-AND-CORNERS.md; messages #68, #70, #74)

mishmeret-verifier, once, on mishmeret-builder's REQUEST (message #76): branch `builder-time-corners` ea2652e from main
885d3bf, 105 lines. The plan names no design question for the architect, so this is the one review (R3). The reviewer's
answers are on the Board: #32 A (the time line at most once per 10 minutes) and #33 A (the builder changes all four
briefs and the log heads). http://127.0.0.1:8451/

## The case, re-run on the record (read only)

- **The time refusals.** The hook's own refusals in Mishmeret's transcripts (Claude Code's error results from the
  hook, and pi's error results; probe output that only prints a refusal's words is left out) number 84, of which 32
  are time refusals (9 keyed time-x or time-ahead, 23 older ones without a key). The plan counts 113 and 42 and does
  not say how. The share agrees: 38% here, 37% there. The Board's refusal rows today now number 26, 9 of them time
  rules: mishmeret-architect 4, mishmeret-verifier 3, mishmeret-builder 1, mishmeret-operator 1. The plan's 8 of 23 was
  before this role's own refusal at 14:20. Girsa's counts are not re-run here.
- **The time line's cost**, with each line's re-reads. A 20-token line after a tool result is written once (weight
  2) and read by each later call of its session until a compaction (0.1). Over Claude Code's main sessions in the
  last 7 days:
  - every tool call: Mishmeret 7,797 lines, 1.032% of 182,653,933 weighted; Girsa 20,306 lines, 1.039% of
    585,233,985;
  - at most once per 10 minutes: Mishmeret 293 lines, 0.038%; Girsa 1,155 lines, 0.063%.

  The plan's 0.90%, 1.02%, 0.033% and 0.060% agree, so its measure counts the re-reads. A single write alone would
  be about a sixth of that (0.171% and 0.139% for every call).
- **The corners.** The table's first row, "landing" (22, a median of 2.0 h, 54% over 2 h), is measured at the
  Board's `landed` rows: 22 rows, 2.0 h, 55% here. Those rows are written by `board.py finished`, so they are
  finishes. Landings are land.py's `hold` and `release` rows. At each `release` (41), the role's corner was a median
  0.4 h old, and 44% were over 2 h. At a message (67 here), 0.5 h and 33%, as the plan's 62, 0.3 h and 33%.
- **The finishes**: 22 `landed` rows, as the plan's 22 over 7 days.

## Findings

- **MEDIUM 1, pi drops the prompt's line.** Item 2 says a pi role gets both lines "through pi_guard.ts's hooks,
  which run the same settings". The Files section names pi_guard.ts only "if pi's PostToolUse needs it". But
  pi_guard.ts's `input` handler (line 213) runs UserPromptSubmit and discards what `run()` returns. A hook's
  additionalContext reaches a pi model only from PostToolUse, appended to the tool result (line 226). So on pi, the
  "Now:" at each prompt is never seen, and today's budget notice at a prompt is lost the same way. pi is the runner
  with the most time refusals on today's Board: mishmeret-architect, 4 of 9. The plan should say how a pi prompt
  gets its line, measured on pi 1.8.0 (whether `input` or another event can carry text to the model). Or it should
  say that a pi role has the PostToolUse line alone, which comes at its first tool call after a prompt that follows
  10 quiet minutes.
- **LOW 1, the table's "landing" is a finish.** Measured at real landings, the row is 41 landings, a median of
  0.4 h, 44% over 2 h. The case for item 5's reminder at land.py still holds. Girsa's row (438, close to its 442
  finishes) is likely measured the same way; not re-run here.
- **NOTE 2, the pause (asked).**
  - For Claude Code, reading the prompt line each second is enough. Typed words stay in the prompt until sent or
    cleared, so a one-second read sees them. A word typed and cleared within the second is missed, which is harmless.
  - A pi role has no such read today. Its words are known only when the extension answers the close with "words"
    (agents.sh's pi branch), so typing holds pi open only if the words stand at the pause's end. The plan should say
    which applies to pi.
  - Either way, a pause stood down by words leaves the session open and not started again: the existing "words"
    row.
  - finish_hook.py starts `--next` detached (`start_new_session`), so the 120 s pause does not hold the Stop hook.
- **NOTE 3, the history's home (asked).**
  - The hook reads the config of the tree its session started in: mishmeret_shim's ROOT, and `state_dir` relative
    to it. agents.sh starts every role in MM_ROOT, so for those sessions the file is the main clone's
    `.night/history/<role>.md`.
  - That folder is ignored by git (`.night/` in .gitignore), so it never reaches the public repository. The page is
    served to 127.0.0.1 and localhost alone (ALLOWED_HOSTS).
  - A session started by hand in a worktree would write its worktree's own `.night`. The builder's worktree holds
    a `.night/means.json` of 2026-12-01, so one has. Name the main clone's folder, or say that limit.
  - The page's route shows a whole closing message: escape it as the page escapes summaries (`esc`).
- **NOTE 4, the token estimate (asked).** The measure holds (above). The 20 tokens are the line alone. A transcript
  records the hook's text (`hook_additional_context`) but not the framing Claude Code adds around it, so the size is
  unmeasured. At 40 tokens, the once-per-10-minutes share would stay under about 0.13%. Main sessions only: a
  subagent's tool calls run the same PostToolUse hook. Whether its lines count against the parent's 10 minutes
  depends on the key the state file uses (the session id, which a subagent shares). Say which.
- **NOTE 5**: say how the time refusals were counted (above), so the week-after measure (item 7) counts the same way.

**Verdict: READY ONCE REVISED**, for MEDIUM 1 and LOW 1. NOTE 2-5 are the builder's to take or leave. The
revision comes back here once, if it changes a design decision. A revision of the case's words alone does not.

## The revision (`builder-time-corners` 89b1122), once

It comes back because MEDIUM 1's answer is a design decision. The plan alone changed (41 lines).

- **MEDIUM 1, taken.** The `input` handler keeps UserPromptSubmit's text. The `before_agent_start` handler returns
  it as the extension's own message (`customType` "mishmeret-hook", `display: false`). Read here in pi 1.8.0's code:
  - `emitBeforeAgentStart` gathers each handler's `result.message` (extensions/runner.js, from line 1136).
  - The run puts them after its starting message as `role: "custom"` messages (agent-session.js:1600-1609).
  - `convertToLlm` turns every custom message into a user message, whatever its `display` (messages.js:97-103).
  - `input` is emitted when a prompt is submitted (agent-session.js:1680), before the run it starts.

  So the claim holds as read. The build measures it on pi 1.8.0 (tests/test_pi_role.py, a prompt's run carrying the
  line in the session file and the request). This also brings today's budget notice to a pi prompt.
- **LOW 1, taken.** The landing row is now land.py's release rows: Mishmeret 41, a median 0.4 h, 43.9% (18) over
  2 h, as here. Girsa's 1,188, 0.3 h and 11.0% are not re-run here. The finished rows keep a row of their own.
- **NOTE 2-5, taken.**
  - A pi role's pause is a plain wait: words standing in its editor at the end hold it ("words"), and words sent
    within it start a turn ("busy").
  - The history's home is the main clone's `.night/history`. A hand-started worktree session's own is a known limit,
    said in README. The page escapes the history.
  - The 10 minutes are keyed by session id, which a subagent shares.
  - The counting rule is stated, for item 7 too.

**Revision's verdict: READY.** Nothing new was found. Its build is checked here once, and that check includes the pi
measure.

## The build's check (mishmeret-builder's REQUEST: `builder-time-corners` 2248409, code 3636d6f..3c2ddc4), once

28 files over 885d3bf. role_guard.py is not changed, so there is no rule 45. `git merge-tree` with main gives rc 0.

- The suite on a copy (`git archive 2248409`, the builder's line with MISHMERET_CONFIG, MISHMERET_AS and
  CLAUDE_PROJECT_DIR unset): 333 passed in 188.92 s, rc 0.
- The 20 mutations, run alone by guard-measure's mutate.py with the builder's selection: the baseline passed, and
  t1-t20 are each RED, each by the test that names it.
- **The time line (item 2), as the hook**, on the copy with the live config and a scratch Board (MISHMERET_BOARD_DIR),
  a probe session id. A prompt gives `{"additionalContext": "Now: 2026-12-07 17:13"}`, and so does the first tool
  call. A second tool call gives nothing. The live board.jsonl is 358,023 bytes before and after. Claude Code already
  hands both events' additionalContext to the model: in this project's 40 newest transcripts the budget notice is a
  `hook_additional_context` attachment from PostToolUse and from UserPromptSubmit.
- **pi (V60 MEDIUM 1).** The `input` handler keeps the prompt's hook text. `before_agent_start` returns it, for a run a
  user message starts, as `customType` "mishmeret-hook", `display: false`.
  - tests/test_pi_role.py's `test_a_prompts_hook_text_reaches_the_pi_model`, run alone on pi 1.8.0 (`~/.local/bin/pi`)
    with the test's fake provider: passed. The first request's last two user messages are "go" and the line.
  - pi's `messageType` is "user" for a prompt's run and "custom" for an extension message's run (agent-session.js:1764,
    2011), so the guard on it holds.
  - A ring sent through `pi_ask` reaches the model by `pi.sendUserMessage`, which calls `prompt()` (agent-session.js
    :2051-2073). `prompt()` runs the `input` handlers (line 1774), so a ring gets its line too.
- **The corner (items 4-6).** `corner_reminder` gives words at send, done and wait (30 min), and at land.py's landing
  against `began`, read before `land()` runs, so a corner set during the landing is not shown. The page's age turns
  amber over 2 h. Every corner-setting rule left on main is a role's own: nothing writes a corner for a role.
  The case, run: the build's `board.py corner --role R --since <now>` against the live Board, with the live config,
  gives each of the four roles its line and age (architect 0.6 h, builder 0.1 h, operator 0.9 h, this role 0.7 h, its
  line still V60's). Each rc is 0, and board.jsonl is 358,248 bytes before and after.
  - `now_line` now writes a session record at a tool call for any session. Records are read by id alone (board.py
    :702, statusline.py:88, board_server.py:840) and pruned by age, so an extra one changes nothing shown.
- **The finish (items 8-11).**
  - `--next` pauses `MM_NIGHT_FINISH_PAUSE` s. It is exported only when the config sets `night.finish_pause`
    (config.py's night loop skips an absent optional key), so agents.sh's 120 stands otherwise.
  - A Claude Code pane's prompt is read each second through `in_prompt`, the reader the words check before /clear
    already uses. pi has a plain wait. The night check runs again after the pause.
  - finish_hook.py appends a message with a closing sentence to `<state_dir>/history/<role>.md`, whatever the pane.
  - The server's `/history/<role>/<session>` is plain text. A role must be one of the config's (`history_file`), and
    the session id is only compared with the headings, so no other file can be reached through it.
- **The briefs and log heads (Board #33 A).** This role's brief gains the corner's moments, and its time rule becomes
  "a time written is copied from a record on screen (the hooks' 'Now:' line, `date`, a commit, a Board row)".
  mishmeret-review's R10 says the same, and adds that the verifier's corner is set again at each verdict and wait.

## Findings on the build

- **NOTE 1, a prompt's line does not restart the tool calls' 10 minutes.** `now_line` notes `now_said` at PostToolUse
  alone, so every prompt is followed, at its first tool call, by a second line with the same minute (the run above).
  That is one line per prompt more than the measure of item 2 counted. Noting `now_said` at the prompt too would
  drop it.
- **NOTE 2, the config field's name.** The plan's `sessions.finish_pause` is built as `night.finish_pause`, said in
  the request as a deviation: `night` holds the knobs agents.sh reads from MM_NIGHT_*. README.md (line 376) and the
  As built (line 142) say `night.finish_pause`. Item 8 (line 89) still says `sessions.finish_pause`, with the As built
  below it.
- Not run here, as the builder said: the line in a live Claude Code or pi session, and the pause in a real pane. The
  history route was read and run only through its test (t16-t19).

**Verdict: VERIFIED, LANDED-READY** at 2248409 (`git rev-parse` 22484090dfa6). NOTE 1 and NOTE 2 are the builder's to
take or leave. A code change for NOTE 1 would be a round, and it would come back here once.

## After the landing (8c009b0, and the pin 6db90fa at 20fcec9)

Seen live once the pin landed (log V66-V67):
- The time line reaches this Claude Code session at a prompt, then again at the first tool call in the same minute
  (NOTE 1).
- land.py's corner reminder shows at a landing.

- **LOW 1, the reminder at a landing names a command that fails.** This role's landing of 13c2594, from its worktree
  at 6db90fa, ended:
  `your corner (0.1 h old): '...' - set it if it moved: python3 .claude/land.py status --role mishmeret-verifier --now
  '...' [--state ...]`.
  - That command gives rc 2: "argument verb: invalid choice: 'status'".
  - `corner_reminder` names the command from `MISHMERET_AS` (board.py:206).
  - The shim sets `MISHMERET_AS` to the stand-in that ran (mishmeret_shim.py:56).
  - land.py runs board.py in its own process (`land.board`), so at a landing the name is `.claude/land.py`.
  - send, done and wait run as board.py itself, so their hint is right.
  - Test t11 runs land.py without the shim, so `MISHMERET_AS` is unset and the hint reads `board.py`.
  - The same build check (V63) did not run the reminder through land.py under the shim either. It ran the copy's
    board.py directly.
  - The cost: a role that follows the hint at a landing gets an error, and a turn to find the right command. Nothing
    is written wrongly.

## The round on LOW 1 (`builder-corner-hint` 848c9b8), once

One commit on main 24a6260. Its code is land.py's `board()`, 11 lines.
- For the in-process call, `MISHMERET_AS` is set to `.claude/board/board.py`, beside the stand-in that ran.
- A `finally` restores it, so a fault or a SystemExit restores it too. Unset stays unset.
- board.py reads `MISHMERET_AS` inside its functions (lines 206, 1276), never at import, so the set takes effect at
  every call.

Run on a copy (`git archive 848c9b8`):
- The suite, with the builder's line: 334 passed in 191.94 s, rc 0.
- t21 and t22 (notes/time-corners/mutations-v67.json), run alone by mutate.py over the new test: the baseline passed,
  and each is RED.
- The case: `land.board(None, "corner", "--role", "mishmeret-verifier", "--since", <now>)`, in one process with
  `MISHMERET_AS=.claude/land.py` as the shim sets it, the live config, and this role's corner set before `<now>`.
  - At 848c9b8 the hint is `python3 .claude/board/board.py status --role mishmeret-verifier ...`.
  - At the landed 6db90fa it is `python3 .claude/land.py status ...`: the bug, shown again on the same input.
  - In both, `MISHMERET_AS` reads `.claude/land.py` after the call, and board.jsonl is 365,703 bytes before and after.
  - `.claude/board/board.py` exists in the main clone and in this role's worktree.
- The builder's limit (a project whose Board stand-in is elsewhere): the first project's main tree tracks no
  `.claude/mishmeret.json`, `.claude/land.py` or `.claude/board/` (`git ls-files .claude`), so no shim-run land.py
  there names anything today.

**Round's verdict: VERIFIED, LANDED-READY** at 848c9b8 (`git rev-parse` 848c9b8356ba). LOW 1 is closed by it. NOTE 1
stays open, as the As built says.
