# Plan: --help and a missing argument on usage_tokens.py and role_usage.py (message #81)

mishmeret-operator's message #81, relaying girsa-operator's #80 (Girsa's 0PQ, filed by girsa-builder; LOW, no gate
depends on it): "a parser on each, --help, a missing argument named in one line, exit 2". Girsa takes it at a later
pin move. Its turn, on the reviewer's "After the ring fix": after #79, before #83 and ~/Downloads (#66).

## The case

Each form run on main (06c0370) from the builder's worktree, `python3 -I mishmeret/<script> ...`, its exit and its last
line:

| command | rc | last line |
|---|---|---|
| `usage_tokens.py --help` | 1 | `IndexError: list index out of range` |
| `usage_tokens.py` | 1 | the same |
| `usage_tokens.py x.jsonl 2026-12-01` (END missing) | 1 | the same |
| `role_usage.py --help` | 1 | `ValueError: time data '--help' does not match format '%Y-%m-%d'` |
| `role_usage.py 2026-13-45` | 1 | the same, for `2026-13-45` |
| `role_usage.py closing`, `context`, `synthetic-after p` (PATH or EPOCH missing) | 1 | `IndexError: list index out of range` |

usage_tokens.py reads `sys.argv[1..3]` at once, with no parser; Girsa's operator-sessions skill runs it through its
`tools/usage_tokens.py` (#81's words). role_usage.py's main takes its first word as a day, unless it is one of the
night run's three commands (agents-morning.sh:276, :306, :396), which read their arguments by index. This builder's
state lists "role_usage.py takes `--help` as its day" as open.

## What changes

1. usage_tokens.py: an argparse parser - TRANSCRIPT, START, END, optional MARK, its help the comment's line. `--help`
   prints it, exit 0; a missing argument is argparse's usage and one line naming it, exit 2. The rest unchanged.
2. role_usage.py's main: an argparse parser for the table - an optional DAY, checked as `YYYY-MM-DD` (a bad day is
   one line, exit 2), its help naming the three night commands. Each night command gets a parser of its own, `prog`
   "role_usage.py closing" and so on: PATH, and EPOCH for synthetic-after; a missing one is one line, exit 2. Their
   output and exits otherwise as today (closing's exit 1 when not said; the callers pass every argument and read a
   failure as before: `|| echo 0`, a non-zero `closing`, an empty `synthetic-after`).
3. Tests: each script with `--help` (exit 0, its usage), with an argument missing (exit 2, the missing name in one
   line, no traceback), and role_usage.py with a bad day (exit 2); each red with its parser's line taken out.

## Not in this piece

- Any change to what either script counts.
- Girsa's `tools/usage_tokens.py`, Girsa's own (girsa-operator's at its pin move).

## Files

- mishmeret/usage_tokens.py, mishmeret/role_usage.py
- tests/test_usage_help.py (new)
- notes/PLAN-HELP.md, notes/LOG.md

## As built

- The plan reviewed by mishmeret-verifier (V72, READY): NOTE 1 taken - the bad day's test is `2026-13-45`, a real
  date's check (`datetime.strptime`), not a pattern.
- As planned, with one more row: a bad EPOCH (`synthetic-after p x`), argparse's "invalid float value", exit 2.
- The day's checker is `_day_arg`: named `_day` first, it shadowed role_usage.py's own `_day(ts)`, and four tests in
  test_pi_piece2.py failed until renamed.
- Mutations `notes/help/mutations.json`, h1-h5 (usage_tokens.py's parser; the day's date check; the night parser; the
  table's parser; EPOCH's float), each RED (mutate.py, baseline passed). Suite 335 passed.
