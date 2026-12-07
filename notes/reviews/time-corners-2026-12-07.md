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
