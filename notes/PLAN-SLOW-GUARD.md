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
- RULE 45, THE WHOLE RECORD, each command as the role that ran it, main's guard at dc7c9d7 beside this one (three
  processes, #2233). No decision differs:
    Mishmeret's 47,897: 0 differ, 0 faults. Over 12 seconds: 1 before (14.3 s), 0 now (the longest 3.5 s).
    The first project's 277,940: 2 differed and 8 on each side took over 12 seconds, up to 966 s. The run had been
    paused, five times, in the middle of a judgment. Those and Mishmeret's one, 17 commands, judged again alone: 0
    differ; one is over 12 seconds, 12.7 s before and 3.7 s now.
    The other 325,820: 4,025 s of judging before, 3,461 s now.
  Then every command as one role: the builder, Mishmeret's 47,897, 0 differ. STOPPED there on the operator's word
  (#2295), the drill needing the cores: the first project's as its builder, 224,537 of 277,940 judged by both guards,
  0 differ; both projects' as their operators NOT RUN.

## Files

mishmeret/role_guard.py, tests/test_shell_forms.py, notes/slow-guard/mutations.json, the drill's manifest.
