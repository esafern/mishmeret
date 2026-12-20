# The CPU watch by launchd - the plan's review (2026-12-20)

mishmeret-builder's #1600: notes/PLAN-CPU-WATCH.md, one commit on main, 19a9afe8d5896aba7358d715676a00c582dfb204
(`git log main -- notes/PLAN-CPU-WATCH.md`: 19a9afe alone). The reviewer's words on it: #127 A, #129 B, #132 B and
#134 A (its OK to come here), read in board.jsonl. No design question went to mishmeret-architect (the Board's
messages #1590-#1600 read: none to it on this plan), so this review is the one read (R3).

Verdict: READY ONCE REVISED - LOW 1-2, NOTE 1-5, NIT 1.

## The case (R1)

Counted on the Board's record (`<scratchpad>/cpu/case.py ~/work/mishmeret-board/board.jsonl`, 1,600 messages):
messages whose text starts "LOW RESOURCE MODE": 50, from mishmeret-operator 49 and Girsa/girsa-operator 1; by date
2026-12-14 18, 12-15 12, 12-16 8, 12-20 12, none on 12-17 to 12-19 - the plan's counts. As 22 distinct notices (one
text to several roles), 12-20's are four: #1559 (18:28:43), #1562 (18:31:09), #1565 (18:33:35), #1568 (18:36:24),
each to the builder, the verifier and the architect. #1538 says nothing watched from 12-16 until 12-20 17:17:45. The
case occurs.

## The measure, run again (R6)

- wake.py (the builder's, copied) against `git archive 5255993` in my scratchpad: the output is byte-equal to the
  builder's wake.txt (`cmp` rc 0): "finished role, due-start wake: message #9001", and the ring for the running role.
- One reading, `/usr/bin/time -p top -l 2 -n 0 -s 2`: real 3.10 s here (2.75 s in the plan; idle 29.2% at the time).
- The job's environment (R26): `env -i PATH=/usr/bin:/bin:/usr/sbin:/sbin top -l 2 -n 0 -s 2` rc 0, two "CPU usage"
  lines, no TERM needed; `env -i PATH=/usr/bin:/bin ps -Ao pcpu,comm -r` rc 0.
- `send --role cpu-watch` refused: read, not run - board.py:1296 at main, `_check_role(role)` before any write.

## Existing code (R5)

- A CPU reading: `git grep "top -l"` over mishmeret/, .claude/, agents.sh, agents-morning.sh and tests/ at main
  finds none; the only reader is the operator's untracked notes/cpu-watch/cpu_watch.sh. cpu_watch.py is the first.
- A small JSON state under a lock: board.py has it twice - `budget_notice` (:1473, `budget_told.json` in the Board's
  folder) and `record_session` (:1519): a `.lock` file under flock, then a tmp file and `os.replace` (NIT 1).
- The cross-project write: `_send_out` (board.py:1344) - see NOTE 1.
- The launchd install: `--install-watch` (agents-morning.sh:175) - see LOW 1.

## Findings

LOW 1 - The key, the pin and the job's command are not ordered. (a) Today's pin refuses the key: `r50key.py` loads
the live config through dbb4eb9's config.load, each in its own process - without the key "OK"; with the plan's
`"cpu_watch": {"also": ["Girsa/girsa-operator"]}` "ConfigError: ...: unknown cpu_watch" (`_exact(raw, FIELDS, p)`,
config.py:259). The plan's "After the landing" (lines 63-65) has the operator add the key with no pin move named; the
key can go in only in the commit that moves Mishmeret's own pin to one carrying it (as 1b's key did, V350), R50 run
there. Before that, `bash agents-morning.sh --install-cpu-watch` runs the pinned script, where the flag is unknown, and
the script refuses no unknown flag: dbb4eb9's flag branches end at :485 and the morning run follows ("Step 1 - waiting
until all the roles are idle.", :522) - read, not run. (b) The plist's command is not named. The watch's plist runs the
project's own `$DIR/agents.sh --watch` (agents-morning.sh:184), which reaches the current pin through the shim each
run; the plan's Files names no stand-in in `.claude/` for cpu_watch.py, nor what the plist runs. A plist naming
the pinned folder's cpu_watch.py runs that pin's code after every later pin move. If never fixed: an operator who
adds the key first finds every Mishmeret tool refusing the config, or the job runs one pin's code for good. Asked:
the pin move and the key in one commit, in "After the landing"; the plist's command through the project's own shim,
as the watch's is; the build's case run under the plist's environment.

LOW 2 - A pair has no least gap. Line 32 pairs a reading with "the last within 150 s"; nothing holds the two a minute
apart, which #129 B and the line for ~/work/CLAUDE.md say. "Not in it" (lines 57-59) names a hand run of cpu_watch.py
as harmless; a hand run seconds after the job's run writes its reading, and the two pair. That is how #1562 ended the
mode: "45.71% at 18:29:55, then 41.31% (18:30:00)" - five seconds apart, its own text in board.jsonl - and #1565 put
it on again two and a half minutes later. If never fixed: a hand run turns the mode on or off on two readings
seconds apart. Asked: a least gap (launchd's 60 s less a margin), or a hand run that writes no reading; a test for a
pair under it.

NOTE 1 - The copy to `also` drops the flag. Lines 43-46 write `"notice": true` on this Board's messages and the copy
"as `_send_out` does"; `_send_out` (board.py:1344-1361) writes type, msg, ts, role, to, text and project, no notice.
If never fixed: once Girsa's pin carries #132 B, its watch still starts girsa-operator for every notice. Asked: the
copy carries the flag, and the second placeholder Board's test reads it; `notice()` reaches the other Board through
`_send_out` (an extra field), not a second copy of its accept check and write.

NOTE 2 - A notice's ring starts a role's idle limit over. `role_usage.last_work_end` (:219) counts every turn but a
KEEPALIVE's as work (girsa-verifier's MEDIUM 1: "a ping's turn had restarted it"); the ring is a turn. Each role's
`on_call.idle` is 7,200 s (the architect's limit the lesser of that and its 95th percentile). If never fixed: each
notice rung into a running idle role keeps it up two more hours, at any hour; on an evening like 12-20 (four notices
in eight minutes) each idle role takes four turns. The builder's to weigh, or
the reviewer's under #132 B.

NOTE 3 - `comm` names no owner. Under `env -i`, `ps -Ao pcpu,comm -r` gave the executable's whole path: the first two
rows were Python.app's `.../MacOS/Python` (95.5%, 27.5%), the third fseventsd. "The name only" (line 39) reads
"Python, Python, fseventsd". If never fixed: a role cannot tell from the notice whether the heavy job is its own,
which the operator's notices said (#1559: "two pytest runs ... in mishmeret-verifier's scratchpad"; #1565: the copy
"run by girsa-demo-operator's session"). Take or leave.

NOTE 4 - Line 45's "No session can send free text under the name" does not hold for the plan's own `notice(text,
to)`: its text is an argument, and any session can import board through the shim; the guard reads no such call (as
for `board.send` under any role's name today - board.py:1338, "It stops a mistaken sender, not a lying one"). Read,
not run. No guard rule stands by R1's reach (no main, push, role's authority, the reviewer's files or a secret);
asked: the sentence says the reach, not an absence.

NOTE 5 - Line 35's message to the operator after five failed reads: the plan does not say whether it carries
`"notice": true`. If never fixed: the build picks whether a 03:00 failure starts the operator. Asked: say which.

NIT 1 - Line 30's lock: name the pattern of `budget_notice` and `record_session`, so the build reuses it.

## The builder's four

- No guard rule for the name: right, by its reach (NOTE 4 on the wording).
- The 150 s window: right as the most (one missed run paired, a sleep's gap not); LOW 2 for the least.
- `cpu_watch` as one optional key outside config.PARTS: right - no part's reader needs it but the install, like
  `projects`; its check can refuse an `also` project that `projects` does not name. It lands with the pin move (LOW 1).
- board.py for `notice()`: yes - it holds `_append`, `_next` and `_send_out` (NOTE 1).

Probes and outputs: `<scratchpad>/cpu/` (case.py, r50key.py and their outputs, wake-out.txt, top and ps under env -i).
