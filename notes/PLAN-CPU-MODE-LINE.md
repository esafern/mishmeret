# The CPU watch's mode in the hook's line, not a message and a ring

The reviewer's answer A on Board #148; mishmeret-architect's request #1796, conditions 1-6
(notes/design/cpu-watch-rings-2026-12-22.md). It replaces #132 B (a notice rung into every role) for this project's own
roles. #129 B, two readings each way, stays.

## The case

On Mishmeret's Board, 2026-12-21 01:27 to 12-22 23:52: 78 changes of mode (39 on, 39 off), 312 notices, 227 rings that
name one. The design counted what 88 of the rings cost: 285 model calls, 57.7 million tokens read from the cache. Of the
198 turns the rings began, 175 did nothing but the inbox (the verifier's count, #2097).

THE USE OF A RING: an OFF wakes a role that holds a heavy job for the mode's end. In 17 of the ON turns the role said it
held one, and at least three OFF turns started it. Design 6 keeps that.

## The design

1. THE WATCH KEEPS ITS LAST CHANGE: `run` in cpu_watch.py writes `change`, `{"at", "text"}`, beside the mode in
   cpu_watch.json. The text is today's notice, whole: the pair's readings, and for ON the busiest processes.
2. ONE READER, `board.cpu_notice(sid)`, beside `budget_notice`: that text, or None.
   - ON to a session not told of that change; OFF to one that was told an ON. What a session was told is `cpu_on` in
     its own record (sessions/<sid>.json), so it goes with the record at `prune_sessions`.
   - None with the last reading older than CPU_STALE (150 s, which cpu_watch.py's MOST becomes: one number), after a
     failed read, or with no state file (a project that runs no watch).
3. board_hook.py adds it where it adds `budget_notice`, at a prompt and after a tool call; pi's sessions run the same
   hook. Not to a subagent, whose session id is its parent's: told there, the parent would never hear it.
   `budget_notice` had that fault, and the same condition now covers it (#2097 NOTE 1).
4. AFTER A COMPACTION: SessionStart with source `compact` marks a told session as told of no known change, so its next
   call says ON again, or OFF if the mode went off meanwhile. A session record that cannot be written costs neither the
   brief nor the prompt's other lines (#2097 LOW 1): the mark stands inside the `try` that hands the brief back, and
   cpu_notice says its words all the same.
5. NO MESSAGE TO THIS PROJECT'S ROLES ON A CHANGE. The `also` roles keep their notice, the operator its message at the
   fifth failed read. `--dry-run` prints the state, so the change with it, and the `also` notices.
6. HELD WORK WAKES (#2097 MEDIUM 1): the ON, for this project's sessions, ends with a line to run in the background,
   `until grep -q '"mode": "off"' <board_dir>/cpu_watch.json; do sleep 30; done`. It ends when the mode does, and a
   background command's end wakes a Claude Code session.

COSTS, NAMED
- A session told ON while the watch then dies is not told OFF, and the wait does not end, until the watch reads again. A
  dead watch rang nobody either.
- A role that holds work and does not run the line is not woken. pi has no background wait: its role (the architect's)
  hears OFF at its next prompt. None of the 17 turns that held work was that role's.
- An ON that began before the pin moved has no `change`: nothing is said until the next one.
- Two tool calls ending together may both say it.
- A session waiting on one long call hears a change when that call ends.

NOT HERE: the notice's own code (`"notice": true`, NOTICE_RING) stays for `also`; a pi role named in `also` still has
its idle clock moved by the ring.

## The prototype

On scratch, about 30 lines, its hook run as Claude Code runs it on a placeholder project:
- no watch: nothing; ON: said at the next call, the call after it nothing; at a prompt too; a subagent: nothing.
- a compaction: ON said again, once. OFF: said once to that session, nothing to one never told ON.
- an OFF missed and a new ON: the new ON. A reading 200 s old, and a failed read: nothing.
- tests/test_cpu_watch.py: 3 of 5 fail, each on the notices to this project's roles that condition 4 takes out.

## The build

- tests/test_cpu_watch.py: 7 passed, two of them new. The whole suite: 509 passed.
- 16 mutations, each RED. The CPU watch's own 26 and time-corners' t1-t3 run again, each RED; two of those rows moved
  with the code and were repointed (cpu-job c10, time-corners t3).
- Two were GREEN at first: a rewritten test read a Board that no longer gets the notice (cpu-job c5), and a fault hidden
  by the hook cost the prompt's time line unseen (c6). Both tests mended.

## Files

- mishmeret/board.py (`cpu_notice`, CPU_STALE), mishmeret/board_hook.py, mishmeret/cpu_watch.py
- tests/test_cpu_watch.py: the three tests changed; condition 5's four, the compaction, the subagent
- notes/cpu-mode-line/mutations.json and its entry in .claude/skills/mutation-drill/manifest.json (Board #80 A); the two
  moved rows, in notes/cpu-job/mutations.json and notes/time-corners/mutations.json
- docs/REFERENCE.md ("The CPU watch", the config table's `cpu_watch` row), README.md (its line)

## For the operator

The pin's move brings it; no settings entry changes, since board_hook.py already runs at both events. The operator's
brief says the mode's notices come from "cpu-watch": that sentence is the operator's to change.
