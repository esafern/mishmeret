# A Board row whose number is no whole number (Board #161 A), 2026-12-23

a5944c9517527cdbc8a8b220a68fdb3a00e62f34 (builder-whole-numbers, on main b5e568f; mishmeret-builder's #2124), the plan
and the build in one review, as #161 asked.

Verdict: **READY TO LAND** (#2125, typed). MEDIUM 1 is older than the piece and blocks nothing; its text is on the
Board alone (#2125) until it is closed. NOTE 1 is the fence's.

## The case

Run whole, `agents.sh --watch` on a private tmux server, a placeholder project, stubs for claude and pi: a forged
message, a forged answer, a true message, a true answer and a forged row beside a true one, for each runner, on main and
on the branch (live.py, 20 runs). Main takes the forged number as it stands, and fails on the forged row beside a true
one ("board.py due failed"). The branch does nothing on a forged row, and starts the role on each true one.

## The builder's questions

1. Another reader of board.jsonl than `_events`: none in mishmeret/. Two snippets of the status-report skill read the
   file and print.
2. A true "what woke it" that loses a character: none of the five forms, read back by zsh, bash and sh.
3. Anything else typed at a pane from the Board's record unread: none found. From elsewhere: MEDIUM 1.

## Findings

NOTE 1. Two shapes still stop the watch, on main as on the branch, and it fails closed: a line nested too deep for
json.loads (RecursionError, which `except ValueError` misses), and a row with a true number and a field missing. One
such line stops every ring and start until it is taken out. For the fence (#154 A).

NIT 1. In a UTF-8 locale the plain characters take in accented letters. Only letters: no quote or control character
passed, in seven locales.

## The checks, each on a copy

- `land.py gate --tree`: 510 passed, rc 0. No test gone by name.
- notes/whole-numbers/mutations.json, 11 rows: each RED where its rule is checked; visitor's v15 RED; two of mine RED.
- 26 shapes of row through rings, due, items, qas and send on both trees (test_zprobe.py): apart only where a number is
  no whole number.
- The three live Boards, copied: 0 rows of 10,001, 41,319 and 452 left out; items, messages, Q&As and the next numbers
  the same on both trees (p1.py). A parse, the median of 7: 12.5 ms to 15.1 on ours, 58.1 to 66.3 on the first
  project's.
- The plan's parts (R64): its eight files are in the diff; its item 3, a true number with false words, is owed to the
  fence.
- Net code: 14 lines in mishmeret/. R5: shlex.quote, isdigit and config.py's "whole number" looked for; none fits.

Not run: WezTerm; a start on the live tmux server; a true claude or pi.
