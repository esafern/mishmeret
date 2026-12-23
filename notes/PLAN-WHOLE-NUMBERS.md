# Plan: a Board row whose number is no whole number wakes nobody (Board #161 A)

The reviewer's answer on Board #161, 2026-12-23: "Fix it now, then push". The finding is the builder's #2113; its
reach is told there and on #161, not here, until the fix is on main.

## The case

The watch wakes a role by a row's number: "message #N", "#N answered". `board.py` takes N from board.jsonl as it
stands. Every writer of ours numbers by `_next`, a whole number, but a row can be written to the file by hand, and
nothing looked at N again.

- REPRODUCED on a placeholder Board: a message and an answer whose number is text were each returned whole by `rings`
  and by `due`. A row numbered in text beside a true one made both raise a TypeError, so that the watch rang and
  started nobody.
- ON THE RECORD: no such row. The operator read the live Board's 9,931 rows (#2114); the build's own read, by the
  rule below, would leave out 0 of 9,978 rows here, 0 of the first project's 41,206 and 0 of the second's 451.

## The design

1. WHERE THE RECORD IS READ, `board._events`: a row whose `id`, `msg` or `qa` is not a whole number is left out and
   named on stderr, as a line cut off already is. So is an item, a message or a Q&A with no number, and a row that is
   no object. `true` is no number.
   NOT IN `_new_work`, as #2113 proposed: `rings` and `due` both read by `_events`, as every reader and `_next` do, so
   the one check covers the wake's words and the row that stopped the watch. A second one in `_new_work` could never
   be reached.
2. THE START'S LINE, `agents.sh`: one function, `woken`, for both runners, puts what woke the role on the line in
   letters, digits, space, `#`, `_` and `-` alone. The true words ("message #7", "#7 answered", "with <role>",
   "again") pass unchanged.
3. NOT COVERED: a row with a true number and false words. A role that can write the file can still ring another role
   for a message of its own making; the record's own protection is the fence's (Board #154 A).

IN THE SAME ROUND: tests/test_term.py's first-pane test wrote a pane's whole environment, values too, into pytest's
temporary folder; it writes the names alone (#2116). notes/visitor's row v15 found its text twice since 9cefc3f; it is
aimed by the whole line (mishmeret-verifier's #2110, NOTE 2).

## Files

mishmeret/board.py, mishmeret/agents.sh, tests/test_board.py, tests/test_sessions.py, tests/test_term.py,
notes/whole-numbers/mutations.json, notes/visitor/mutations.json, .claude/skills/mutation-drill/manifest.json.

## The tests

- tests/test_board.py, `no_whole_number`: text, text of several lines, a fraction, true, none and a list as a
  message's, an item's and an answer's number; no ring, no start; each row named; a true row beside them rings, starts
  and is numbered on.
- tests/test_sessions.py, `run_by_pi_starts`: what woke it, quotes and signs in it, on the five start lines of both
  runners, behind the stub tmux.
- The mutations: notes/whole-numbers/mutations.json, 11 rows.
