# Plan: a role run by pi, first class - piece 2, its reports and its resume

The second piece of the reviewer's #18 A ("parity in two pieces: on call first, the reports and resume second"), as
notes/PLAN-PI-FIRST-CLASS.md's "Not in this piece" names it: the token report and the means from pi's session files
(mishmeret-architect's condition 10, the first review's NOTE 1-2), config.py:246's `claude` requirement (condition 9),
`--resume` by `--session` (condition 8's second half); and mishmeret-verifier's V45 NOTE 3 (the mean idle limit reads
Claude Code's transcripts alone). Measured on pi 1.8.0, on the seven pi session files of this machine
(`~/.pi/agent/sessions/*/*.jsonl`, 3,542 lines), 2026-12-07.

REVISED (the first form, c596ae7, is in git) on mishmeret-verifier's review (notes/reviews/pi-piece2-2026-12-07.md,
7655604: READY ONCE REVISED) and mishmeret-architect's answers (notes/design/pi-piece2-2026-12-07.md, f3083c0,
conditions 1-8): MEDIUM 1 and conditions 4-6 in item 1 (a call is any entry carrying usage; the compaction counted);
Q1, conditions 1-3, in item 1 (each runner's cache write split by its own field); Q3, conditions 7-8, in item 4 (no
default folder); LOW 2 in item 2 (transcript() stays Claude Code's); LOW 3 and NOTE 6 in item 5, which waits on the
reviewer's Board #30; NIT 1 in the measures. Taken: NOTE 2 (the request rule by `parentId`; a hand-made test file),
NOTE 4 (the case's limit after the means are written again). Left: NOTE 3 (pi's idle cache warming is pi's own
setting, not this piece's), NOTE 5 (an unnamed file counts under "(no role)", as item 2 has it).

## The case

On the record, today (2026-12-07): mishmeret-architect has run under pi since 11:06 (Board #23 A; the live case of
piece 1). `role_usage.py 2026-12-07`, run in ~/work/mishmeret, shows it at 57 calls and 1,473,748 weighted - its two
Claude Code sessions alone. Its pi session's file (`~/.pi/agent/sessions/--Users-<user>-work-mishmeret--/`), cut at
12:30:17, holds 107 calls and 9 cache_warm entries more: 238 input, 197,967 cache write, 12,898,022 cache read,
112,273 output, about 2,098,864 weighted (cache write at 1.25, below). The report shows under half of what the role
spent today, and the role-week chart the same.

Its on-call idle limit (4,450 s at its 11:06 start) is 150% of the mean gap between the requests to it, read from
Claude Code's transcripts alone (`request_means`, role_usage.py:231): every request it takes under pi is left out, so
the limit stays at its Claude Code history's (V45 NOTE 3). And `agents.sh --resume` starts it fresh (agents.sh:104),
its context lost, where a Claude Code role is resumed. A project whose roles all run pi cannot give `transcripts` at
all: config.py:246 requires its `claude` folder.

## What pi's file holds (measured)

- One entry per line, each with `id`, `parentId` (the tree), `timestamp`. `session` first (its `cwd`); `session_info`
  carries `name`, the start line's `--name` (the role: pi_start.py gives `--name ROLE`) - in 3 of the 7 files, the
  four without one started by hand without `--name`. A file's name ends with its session id.
- A call is any entry carrying a `usage` object {input, output, cacheRead, cacheWrite, cacheWrite1h, totalTokens,
  cost}: an assistant `message` (1,467), a `usage` entry (`kind: "cache_warm"`, 417, pi's own cache warming; an
  extension may append other kinds), a `compaction` (1, input 576,851, output 4,032 - about 597,011 weighted) and a
  `branch_summary` (none on the record; pi 1.8.0 writes its usage, session-manager.js:1221-1235). 1,885 calls in all at
  that cut; totalTokens is input + output + cacheRead + cacheWrite in each, and cacheWrite1h is 0 in each: pi's cache
  writes on the record are the five-minute cache's, listed at 1.25 of input, not the one-hour's 2 (WEIGHTS' `cw`).
- An API error is an assistant message with `stopReason: "error"` (4); a tool's failure a `toolResult` message with
  `isError: true` (58), the guard's refusal among them when its text says "refused by the role guard" (6).
- A request: a user message whose parent (by `parentId`) is an assistant message with `stopReason` `stop`, `aborted` or
  `error` (167), or the system prompt (7, the first). A user message whose parent is a `toolResult` (17) is typed into
  a running turn, not a request. File order and `parentId` agree on the record; no file holds a `/tree` branch (no
  entry the parent of two others in any of the 7).
- pi's folder for a tree: `--<the tree's path, its leading / dropped, every / \ : made ->--` (session-manager.js:296,
  the same line in 1.6.1 and 1.8.0) - each of the 7 files sits in the folder its own `session.cwd` gives by this rule.
  The folder's root moves with `PI_CODING_AGENT_DIR`, `PI_CODING_AGENT_SESSION_DIR` and `--session-dir`.

## What changes

1. ONE READER OF A pi FILE (conditions 1, 3-6, 10). `role_usage._parse_pi(path)` returns `_parse`'s shape: (role from
   `session_info.name`, {date: {"main", "compactions", "models", "errors"}}). A call is every line whose entry carries a
   `usage` object - `message.usage` or its own `usage` - whatever its type or kind, once per line, on every branch (a
   call on a branch left by `/tree` was spent all the same). Its cache write is split by its own field: `cw` =
   cacheWrite1h (weight 2), `cw5` = cacheWrite - cacheWrite1h (a new WEIGHTS kind, 1.25), an absent cacheWrite1h 0.
   The compaction is counted, and `compactions` counts `compaction` entries. Claude Code's `_parse` splits its own the
   same way (condition 2): `cw5` from `cache_creation.ephemeral_5m_input_tokens`, `cw` from
   `ephemeral_1h_input_tokens`, the whole of `cache_creation_input_tokens` as `cw` where `cache_creation` is absent (no
   number on the record changes: Claude Code's five-minute share is 0). The table's cache-write column shows `cw` +
   `cw5`. `_parsed` picks the reader by the runner whose folder the file is in.
2. THE TOKEN REPORT READS BOTH FOLDERS. `role_usage()` walks the tree's folder of each runner the config's
   `transcripts` gives; `config.transcripts(tree, runner="claude")` gives each by its own rule. A file with no role is
   counted under "(no role)", as a Claude Code transcript with no `agent-name` is. `transcript()` STAYS Claude Code's
   (LOW 2): last_work_end, turn_ended and board_server.py:653/701/721 parse what it returns as Claude Code records, and
   a pi file there would make last_work_end None, so the watch would never finish a pi role. `session_facts` finds a pi
   session's file by its own lookup, `_pi_file(session_id)`: the pi folder's file whose name ends with `_<id>.jsonl` -
   the facts a pi role's "landed" row carries (board_server.py:745).
3. THE MEANS READ BOTH (V45 NOTE 3). `request_means` reads pi's files by the request rule above, each user message's
   parent found by `parentId` (NOTE 2), into the same {role: mean}. A role's gaps join across runners.
4. THE CONFIG (conditions 7-8, 9). Where the config has the sessions part, `transcripts` names a folder for each runner
   a role uses, `claude` no longer required where no role uses it; config.py refuses otherwise, naming the runner and a
   role that uses it ("transcripts gives no folder for pi, which mishmeret-architect runs"). No default. A runner no
   role uses may be named, or not. `claude_projects` stays read as `transcripts.claude`. Mishmeret's own config gives
   `transcripts` with both runners in the commit that moves its pin to this piece (the operator's); the first
   project's, with no pi role, is unchanged. All three pins in use have RUNNERS ("claude", "pi"); each project's config
   is loaded under the new reader at the build (the verifier's R50).
5. `--resume` BY `--session` (condition 8) - ON THE REVIEWER'S BOARD #30 (no resume on the record since 2026-11-10; the
   verifier recommends leaving it until one occurs). If built: first measured in a private tmux server (LOW 3: pi
   1.8.0's `--session <file>` with a first message - the context kept, session_start's reason, the presence's session
   id, `--name` on a resumed file); a role's last pi session found by the session id of its last Board start row,
   whose file `_pi_file` finds (NOTE 6); agents.sh's `start_role` gives a pi role `pi_line ROLE` plus `--session <its
   file>`, its first message the resume note, not the agent file's `initialPrompt`. Condition 18's refusal stands first.
   If left: README says a pi role's `--resume` starts it fresh, as now.

## Not in this piece

- The other readers of a session (last_call, synthetic_after, said_closing, last_words, turn_ended, last_work_end):
  piece 1 reads a pi role's state from its presence; they stay Claude Code's.
- V45 LOW 1, `is_pi` by the live session's kind: its own small piece after this plan (#29 A).
- V47 NIT 1, NOTE 2-3; guard.sensitive_paths and guard.scripts (their own plan); pi's cache warming while idle (NOTE 3).

## Files

- `mishmeret/role_usage.py` (items 1-3), `mishmeret/config.py` (items 2, 4), `mishmeret/board_server.py` if its
  table shows cache write (item 1's column), `README.md` ("A role run by pi"; the config's `transcripts`), this plan;
  item 5's, if built: `mishmeret/role_sessions.py`, `mishmeret/agents.sh`, `mishmeret/pi_start.py`.
- `tests/pi/session-tree.jsonl`: a small file made by hand in the measured format (NOTE 2), no real session's text (the
  repository is public), holding one of each (condition 5): an assistant call; a cache_warm entry; a `usage` entry of
  another kind; a compaction with usage; a branch summary with usage; a `/tree` branch left behind (an entry the parent
  of two); a call with both cache kinds (cacheWrite 10, cacheWrite1h 4: 6 x 1.25 + 4 x 2, condition 3); an API error;
  a refused tool and another failed tool; a request after `stop` and one typed into a running turn.
- `tests/test_pi_piece2.py`: the reader on that file (each usage entry counted once, every branch; cw and cw5; the
  errors; the compaction); Claude Code's split on a transcript line with `cache_creation` and one without; the report
  and the role week with a Claude Code and a pi session of one role; the means with pi's requests (the steered prompt
  not one; the parent by `parentId`, not file order); `transcript()` of a pi session None and last_work_end still read
  from the presence (LOW 2); session_facts of a pi session; the config with only `pi`, with a used runner missing (its
  words), and the folder rule against this machine's real folder names; item 5's, if built.
- `notes/pi-piece2/mutations.json`: each rule's test shown red with the rule taken out.

## Tests and the case

The suite, then each mutation RED. The case, by mishmeret-verifier after the pin: `role_usage.py` in ~/work/mishmeret
shows mishmeret-architect's pi calls (its file's own totals, read by hand); its idle limit reads its pi requests once
the means are written again (means.json, kept once a day at 06:00, or recomputed by hand for the check - NOTE 4); and,
if item 5 is built, `agents.sh --resume` resumes its last pi session with its context.

## As built

- ITEM 5 IS OUT: the reviewer's Board #30, B ("Leave it"). README says a pi role's `--resume` starts it fresh.
- THE CONFIG MOVES IN THIS PIECE, not at the pin (condition 8's timing): `.claude/mishmeret.json` is tracked, and the
  suite loads it (test_own_project.py), so the new reader refused it here while it gave pi no folder. Its
  `claude_projects` becomes `transcripts` {claude, pi}; the pins 8334e4a and b7dd451 load the new form (their
  `transcripts` takes a subset of RUNNERS with `claude`).
- A PROJECT WITH NO CLAUDE CODE FOLDER: `role_usage.project_dir()` is None there, and its readers - transcript(), the
  report, the means, keepalive_due's last_call (now through transcript()), role_sessions' latest sessions - find none
  rather than a folder of the working directory; the shell's MM_PROJECTS is "".
- CONDITION 2 MEASURED: in this project's Claude Code transcripts, 22,283 lines carry `cache_creation`; in each its two
  fields sum to `cache_creation_input_tokens`, and the five-minute share is 0 in all.
- THE READERS ON THE RECORD: `_parse_pi` and `_pi_requests` over the seven files (12:41) count 1,919 calls and 176
  requests; a separate count by file order gives the same two numbers.
- Tests: `tests/test_pi_piece2.py` (7), `tests/pi/session-tree.jsonl`; the fixtures of test_pi_piece.py,
  test_sessions.py and test_config.py give pi its folder. `notes/pi-piece2/mutations.json`: 17 rows, each RED.
