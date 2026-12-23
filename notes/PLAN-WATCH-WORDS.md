# Plan: the watches act on their own words (Board #167 A)

The three small changes that mishmeret-verifier's sweep names a, b and c (#2173). The reviewer's answer on Board #167,
2026-12-23, takes them before the fence. What was found, and its reach, is the Board's #2173, not told here until this
is on main.

## The case

The verifier's trials on a placeholder project, in real panes (#2173): each of a and b had an effect that its owner did
not write. For c, the ON lines of this morning carried folder names whole into every session; a crafted one was not
tried. No misuse is known.

## The design

1. THE WATCH HOLDS board.py's ANSWER (a). `due` and `rings` go into a variable, and the loops read that. `due.txt` is
   written no more. `rings.txt` is touched after `rings` succeeds: its age alone was ever read by others
   (board.ringing()), and a failed pass leaves it to grow old, as before. A role's name in either answer comes from the
   config, so b is not repeated there. An empty answer gives one empty line, passed over.
2. A PANE'S TAG IS CHECKED (b) before a start is typed for it: a tag that is no role of the config's is left alone, as
   `agents.sh ROLE` refuses such a name. The other readers of a tag compare it with a role's name and type nothing of
   it.
3. THE BUSIEST PROCESSES (c): a process's name and its folder in letters, digits and a path's signs, any other run of
   characters one "_", each cut to 60. A folder may still be named with words; they are bounded and hold no line
   break, quote or space.

FOUND ON THE WAY, fixed here: test_check.py's test of a stop failed once in the whole suite under load (1 of 514). It
asked whether a killed background child was gone at once; an orphan answers until launchd reaps it. Counted: 9 of 60
still answered at the first look, all gone in 7 ms. Its three questions now wait up to 5 seconds; a child that was not
killed sleeps 60. check.py is not changed.

COST: `Google Chrome Helper (Renderer)` reads `Google_Chrome_Helper_Renderer_`.

## Files

mishmeret/agents.sh, mishmeret/cpu_watch.py, tests/test_sessions.py, tests/test_cpu_watch.py, tests/test_check.py,
notes/watch-words/mutations.json, notes/watch-faults/mutations.json, notes/cpu-job/mutations.json,
.claude/skills/mutation-drill/manifest.json.

## The tests

- test_the_watch_starts_an_on_call_role..., two cases more: words standing in both files, neither read nor written; a
  tag that is no role's. The case of a failed ring step now holds that nothing due means no role's step.
- test_the_busiest_are_named_in_plain_characters_and_bounded.
- 10 mutations, each RED: k1-k9, and g1 for the test of a stop. k9 was GREEN at first: no test saw an empty answer
  taken for a role. The same guard in the
  ring's loop has no row: without it the loop asks for a role with no name and passes on, at the cost of one read.
- Two stored rows aimed again, their lines having moved: watch-faults' m-ring-file-on-success and cpu-job's c9.
