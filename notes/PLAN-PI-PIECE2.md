# Plan: a role run by pi, first class - piece 2, its reports and its resume

The second piece of the reviewer's #18 A ("parity in two pieces: on call first, the reports and resume second"), as
notes/PLAN-PI-FIRST-CLASS.md's "Not in this piece" names it: the token report and the means from pi's session files
(mishmeret-architect's condition 10, the first review's NOTE 1-2), config.py:246's `claude` requirement (condition 9),
`--resume` by `--session` (condition 8's second half); and mishmeret-verifier's V45 NOTE 3 (the mean idle limit reads
Claude Code's transcripts alone). Measured on pi 1.8.0, on the seven pi session files of this machine
(`~/.pi/agent/sessions/*/*.jsonl`, 3,542 lines), 2026-12-07.

## The case

On the record, today (2026-12-07): mishmeret-architect has run under pi since 11:06 (Board #23 A; the live case of
piece 1). `role_usage.py 2026-12-07`, run in ~/work/mishmeret, shows it at 57 calls and 1,473,748 weighted - its two
Claude Code sessions alone. Its pi session's file (`~/.pi/agent/sessions/--Users-<user>-work-mishmeret--/`) holds 116
calls more: 238 input, 197,967 cache write, 12,898,022 cache read, 112,273 output, about 2,098,864 weighted (cache write
at 1.25, below). The report shows under half of what the role spent today, and the role-week chart the same.

Its on-call idle limit (4,450 s at its 11:06 start) is 150% of the mean gap between the requests to it, read from
Claude Code's transcripts alone (`request_means`, role_usage.py:231): every request it takes under pi is left out, so
the limit stays at its Claude Code history's (V45 NOTE 3). And `agents.sh --resume` starts it fresh (agents.sh:104),
its context lost, where a Claude Code role is resumed. A project whose roles all run pi cannot give `transcripts` at
all: config.py:246 requires its `claude` folder.

## What pi's file holds (measured)

- One entry per line, each with `id`, `parentId` (the tree), `timestamp`. `session` first (its `cwd`); `session_info`
  carries `name`, the start line's `--name` (the role: pi_start.py gives `--name ROLE`) - in 3 of the 7 files, the
  four without one started by hand without `--name`.
- A call is an assistant `message` with `message.usage` {input, output, cacheRead, cacheWrite, cacheWrite1h,
  totalTokens, cost} (1,467 of 1,467), or a `usage` entry, `kind: "cache_warm"` (417, pi's own keep-alive). totalTokens
  is input + output + cacheRead + cacheWrite in all 1,795; cacheWrite1h is 0 in all 1,795: pi's cache writes are the
  five-minute cache's, listed at 1.25 of input, not the one-hour's 2 (WEIGHTS' `cw`).
- An API error is an assistant message with `stopReason: "error"` (4); a tool's failure a `toolResult` message with
  `isError: true` (58), the guard's refusal among them when its text says "refused by the role guard" (6).
- A compaction is a `compaction` entry (1, with `tokensBefore`); its own call writes no usage entry - not counted, as
  Claude Code's compaction call is not either (a known limit, said in the docstring).
- A request: a user message after an assistant message whose `stopReason` is `stop`, `aborted` or `error` (167), or
  after the system prompt (7, the first). A user message after a `toolResult` (17) is typed into a running turn, not a
  request. No file holds a `/tree` branch (no parent with two children in any of the 7).
- pi's folder for a tree: `--<the tree's path, its leading / dropped, every / \ : made ->--` (session-manager.js:296,
  the same line in 1.6.1 and 1.8.0), under `~/.pi/agent/sessions` - each of the 7 files sits in the folder its own
  `session.cwd` gives by this rule.

## What changes

1. ONE READER OF A pi FILE (condition 10). `role_usage._parse_pi(path)` returns `_parse`'s shape: (role from
   `session_info.name`, {date: {"main", "compactions", "models", "errors"}}). Every call in the file counts, on every
   branch: a call on a branch left by `/tree` was spent all the same. Its cache write is kept as `cw5`, a new WEIGHTS
   kind at 1.25; the table's cache-write column shows `cw` + `cw5`. `_parsed` picks the reader by the folder the file
   is in.
2. THE TOKEN REPORT READS BOTH FOLDERS. `role_usage()` and `session_facts()` walk the tree's Claude Code folder and its
   pi folder; `config.transcripts(tree, runner="claude")` gives each runner's folder by its own rule. A file with no
   role (no `session_info.name`) is counted under "(no role)", as a Claude Code transcript with no `agent-name` is.
3. THE MEANS READ BOTH (V45 NOTE 3). `request_means` reads pi's files by the request rule above, into the same
   {role: mean}. A role's gaps join across runners.
4. THE CONFIG (condition 9). `transcripts` gives any of RUNNERS, `claude` no longer required; a runner a role uses and
   `transcripts` does not give takes that runner's own default (`~/.claude/projects`, `~/.pi/agent/sessions`).
   `claude_projects` stays read as `transcripts.claude`. The folder name is tested against this machine's real ones.
5. `--resume` BY `--session` (condition 8). `role_sessions.py`'s latest session per role reads pi's folder too, by
   `session_info.name`; agents.sh's `start_role` gives a pi role with a last session `pi_line ROLE` plus
   `--session <its file>`, its first message the resume note Claude Code's resume gets, not the agent file's
   `initialPrompt`. Condition 18's refusal (a session under its name running) stands first.

## Not in this piece

- The other readers of a session (last_call, synthetic_after, said_closing, last_words, turn_ended, last_work_end):
  piece 1 reads a pi role's state from its presence; they stay Claude Code's.
- V45 LOW 1, `is_pi` by the live session's kind: its own small piece after this plan (#29 A).
- V47 NIT 1, NOTE 2-3; guard.sensitive_paths and guard.scripts (their own plan).

## Questions for mishmeret-architect

- Q1: pi's cache write at 1.25 (a `cw5` kind) - or one `cw` for both at 2, as the report has weighted it so far?
- Q2: every branch counted (spent), or the current branch alone (the session's context)? This plan counts every one.
- Q3: a runner's folder defaulted when `transcripts` lacks it, or the config made to give it?

## Files

- `mishmeret/role_usage.py` (items 1-3), `mishmeret/config.py` (items 2, 4), `mishmeret/role_sessions.py` and
  `mishmeret/agents.sh` (item 5), `mishmeret/pi_start.py` (the resume's first message), `README.md` ("A role run by
  pi": what a pi role lacks), this plan.
- `tests/pi/make_session.mjs`: a pi session file made by pi's own SessionManager (the code `/tree` and compaction use):
  calls with usage on two branches, a `/tree` branch left behind, a compaction, a cache_warm entry, an API error, a
  refused tool and a steered prompt - made at build into `tests/pi/session-tree.jsonl` (generated, no real session's
  text: the repository is public). Its counts asserted by hand-computed totals.
- `tests/test_pi_piece2.py`: the reader on that file (every branch once; cw5; the errors; the compaction); the report
  and the role week with a Claude Code and a pi session of one role; the means with pi's requests (a steered prompt not
  one); the config with only `pi`, with neither, and the folder rule on this machine's names; `--resume` for a pi role
  (the line has `--session` and the note; none when it has no last session, or when one under its name runs).
- `notes/pi-piece2/mutations.json`: each rule's test shown red with the rule taken out.

## Tests and the case

The suite, then each mutation RED. The case, by mishmeret-verifier after the pin: `role_usage.py` in ~/work/mishmeret
shows mishmeret-architect's pi calls (its file's own totals, read by hand); its idle limit at its next start reads its
pi requests; `agents.sh --resume` resumes its last pi session with its context.
