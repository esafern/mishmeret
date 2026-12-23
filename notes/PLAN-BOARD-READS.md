# A message by its number, who holds main, and one wait

## The case

A report on the one-time scripts the agents wrote (2026-08-03 to 2026-12-23) reached the reviewer on 2026-12-23. Its
rows 1 and 2 are ours. The reviewer said yes to `show` and `held`, then asked after the wait, in the builder's pane.

- A MESSAGE BY ITS NUMBER. Once a message is marked done, no command prints it. A role that must read it again parses
  board.jsonl by hand.
- WHO HOLDS MAIN. `held()` is a function; no command asks it. Rows 1's two reads: 4,020 scripts in 424 sessions,
  about 99,000 output tokens in near-copies alone.
- A WAIT. 3,158 shell loops with a `sleep` in the report's waiting groups, 851,536 output tokens. By what each waits
  for (scratch waits.py; the kind is read from the loop's condition by pattern, not by hand):

  | For | Scripts | Oct | Nov | Dec, to the 23rd |
  |---|---:|---:|---:|---:|
  | words in a file | 948 | 394 | 290 | 221 |
  | main free | 727 | 100 | 190 | 434 |
  | a port, or a page | 619 | 223 | 192 | 104 |
  | a process gone (472 by name, 63 by pid) | 535 | 69 | 267 | 169 |
  | a commit, the CPU mode, a file, other | 329 | 104 | 112 | 146 |

  The wait for main grows; the others fall. The report's strict saving, near-copies only, is about 195,000 tokens, its
  largest. Not every loop would become a call: some do work between their looks.

The gain is small beside all output (about 0.1%). The other gain: 406 of these loops show no limit and can run on
after their session has forgotten them, and hand-written readers of the record break when its shape changes.

## The design

All three in board.py, which every project already runs through its own shim: no new file for a project to take.

1. `board.py show N [N ...]`: each message as `inbox` prints it (one function for both, with the words beside another
   project's message), its receiver, and when it was marked done. No such message: refused, with the number. It marks
   nothing.
2. `board.py held`: "main is free", exit 0; or `hold_refusal`'s own words, exit 1, a gone session's hold named so.
3. `board.py wait` takes an item's number, as today, or one of:
   - `--main`: main is free;
   - `--file F`: F exists;
   - `--text F WORDS`: F holds WORDS, a regular expression, F absent being "not yet";
   - `--port N`: something answers on this machine's port N;
   - `--gone WHAT`: process WHAT has ended: a pid (with its start time, since pids are used again), or words that no
     running command line holds, a line with `--gone` in it left out: this wait's own, its shell's, another waiter's.
   It looks every 5 seconds, ends with exit 0, or with 1 at `--timeout` (55 minutes, as for an item), and says which.
   Exactly one thing is waited for. It runs no command given to it, so the role guard has nothing new to read.
4. `hold_refusal`'s words name the wait: "wait for its release (board.py wait --main)". It is read at the moment a
   role would write the loop.
5. The core brief gets one line that names the three: the operator's own text, asked of mishmeret-operator.

Left out: a wait on a commit, on the CPU mode (`--text` on its file does it) or on several things at once.

## Files

mishmeret/board.py, docs/REFERENCE.md, tests/test_board.py, tests/test_guard.py, notes/board-reads/mutations.json,
.claude/skills/mutation-drill/manifest.json, .claude/skills/mutation-drill/overrides.json, notes/LOG.md,
notes/STATE-mishmeret-builder.md. The operator's: mishmeret/briefs/core.md.

## Tests

tests/test_board.py, on a placeholder Board: a message shown after its done, another project's with its words, a
missing number refused; held, free and gone; each wait ended by its own condition and by its limit; words that only the
wait's own command line holds. Each rule red with it taken out, the rows in the drill.
