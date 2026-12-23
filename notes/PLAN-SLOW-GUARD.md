# Plan: the guard asks a question once (#2148, #2209; the operator's go #2212)

## The case

The guard judges every command before it runs, and refuses one it cannot judge in 12 seconds ([too-long]). A command
that runs one of our own long scripts comes near that: `bash agents-morning.sh --help` took 1.25 s at 011fb343 and
5.5 to 6.1 s on main today, idle; 6.4 s by the first project's verifier (#2148). On a busy machine it is refused, and
every such command waits.

The cause, traced: two readers added since ask again what they have been told.
- `_found` (the env gap) looks for a pattern in every substitution of the script. The rules ask the same patterns, and
  each rule that asks where a command stands reads the line twice (the shell forms). 99 searches, 25 of them distinct.
- `_places_before` finds every cd before a command, again for each command of the script: 42 look-ups, 8 distinct.

## The design

1. `_found` keeps its answers, and `_in`, new, keeps a pattern's matches in one text for `_places_before`. Each answer
   depends on its arguments alone (a pattern, a text, its mask), so a kept one is the one that would be found again.
2. Kept for one judgment: check() empties both at its start.

Not kept: `_places_before`'s own answer, which depends on the folder, the reading and the environment too.

Measured in this process, idle, before and after: `agents-morning.sh --help` 5.52 s and 2.26 s; `agents.sh ROLE` 0.96 s
and 0.66 s. What is left is one search of each pattern, which a kept answer cannot save.

## The checks

- tests/test_shell_forms.py: a line of 13 commands and 7 cds asks each search once, and nothing is kept from one
  judgment to the next. 4 mutations, each RED (notes/slow-guard/mutations.json).
- RULE 45. Every 100th recorded command, 436 of Mishmeret's and 2,673 of the first project's, as the role that ran
  each: no decision differs. The whole record: TO RUN, with the commands that take over 12 seconds counted on each side.

## Files

mishmeret/role_guard.py, tests/test_shell_forms.py, notes/slow-guard/mutations.json, the drill's manifest.
