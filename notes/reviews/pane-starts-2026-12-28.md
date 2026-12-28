# A role's start given to a pane: the check (#3010)

mishmeret-verifier, 2026-12-28. Plan and build in one, builder-219 at 8c1e176d7f5f5a1107fddf9e049fdf6f0d9192b2, put on main 2e472d76:
notes/PLAN-PANE-STARTS.md, READY; the build, **NOT YET**: one round, one MEDIUM, four LOWs, two NITs.

What passes, form by form, is on the Board alone until every project's pin has moved.

## The case

Counted again on the three projects' records: 42 commands give a pane another role's start, 38 of them distinct, all the first project's
operator's. My own search by words finds none that the build misses. The case is its reach, another role's authority, as Board #219 A has it.

## The table (R65)

Its rows are from tmux 3.8's manual and its `list-commands`. They were written after the diff was read, not before, as the rule asks. Each was RUN on a
tmux server of its own, with stubs for the programs that start a role, then read by main's guard and by the build's.

- 142 forms: 125 start the role, 17 do not.
- Of the 125, main lets 121 through, the build 44. Of the 17, the build refuses none.
- The operator is let by for its own project's roles and refused another project's; a role's own name passes.

## Findings

Each with its forms on the Board, in the verdict.

1. MEDIUM: a text that a common form of typing can hold is cut short by the reader, and the start in it passes. Nine rows.
2. LOW: a verb of the tmux on this machine that opens a pane is not in the list.
3. LOW: two spellings of a line's end are not read as one.
4. LOW: a script named in the line is not read, where the same script run straight is.
5. LOW: a verb of tmux's that runs a command with no pane is not read, nor named as a limit.
6. NIT: role_guard.py:3896, a space lost. NIT: notes/PLAN-HOOK-COST.md, its last newline lost.

A trial mend of 1 to 5, 12 lines in and 5 out on a copy, closes 24 of the 44 with none of the 17 refused and no answer changed on 3,686 recorded
commands. One stored row (notes/role-sessions/mutations.json, s27) then needs an override. The 20 that stay are for the plan's limits.

## Run

- THE SUITE on the tree that would land: 892 collected, 892 passed, none skipped. Main's test names: none gone, one new.
- THE ROWS: p1 to p14 and the hook's cost's eleven, each RED at its own rule. The 752 stored rows of role_guard.py keep their lines.
- RULE 45, the whole hook, main's guard and the build's, each command as the role that ran it: the third project's 1,874, the first project's 1,933
  with tmux or wezterm, half of ours, 29,379. 0 newly refused, 0 newly let through, 0 faults, the same word for word.
- THE CHANGED RULE ALONE, session_refusal by both, on all 293,634 of the first project's commands, each as the role that ran
  it: 0 newly refused, 0 newly let through, 0 faults, the same word for word; 316 of them, in scripts too,
  give the new reader something to judge.
- THE SESSIONS' SCRIPTS: agents.sh and its options, agents-morning.sh by day and by night, term.sh, agents-lib.sh, as the builder and as the operator on our
  own config: they pass, as on main.

After the verdict: the other half of ours by the whole hook, 29,378 commands, 0 changed, the same word for word (#3025). #3018 called that run
running when it only waited for a slot (#3021 corrects it).

Not run: a popup, which needs a terminal attached; WezTerm; another machine's tmux.

Owed, once every pin has moved: docs/REFERENCE.md:982, a sentence that this piece makes out of date.

Net code lines: 48 added and 5 taken out in role_guard.py. R5: tmux's reader and the variables' are used again; the reader of `$'...'` exists and was
not. Every part of the plan's file list is in the diff. Probes: `.night/verifier-keep/ps3/`.

## The round, 1a6710da6e89bcca42e65f6ee3ec73ffce0fff0d (#3026), its two commits put on main 25a8847f: NOT YET (#3029)

All seven findings are done as asked. One MEDIUM and one NIT are new; the MEDIUM was in the first head too, and the first table had no row for it.

- MEDIUM: a second common form of typing whose text the reader cuts short. The guard has a reader for it, used elsewhere.
- NIT: the plan's limits, by kind, leave out those of tmux's commands that run a command of their own at once.

The trial mend sent with the first verdict faulted the hook on a tmux with nothing readable after it; the builder found it and mended it. The second one,
6 lines in and 2 out, was run for that first: 230 rows cut at every character, 20,254 texts, no fault.

THE TABLE, three parts, 265 rows, each run for real: 176 start the role, 89 do not. Of the 176 main lets 172 through, the round 41, the second mend 21,
which are the kinds that the plan names. Of the 89, none is refused. 88 of the rows were written before the round was read, 35 after.

Run: the suite, 892 collected, 892 passed, none skipped; p1 to p21 and the re-pointed s27, each RED at its own rule; session_refusal, main's and the
round's, on the 3,686 commands of ours and the first project's that name tmux or wezterm: 0 changed, 0 faults; the sessions' own scripts pass; the whole
hook on a long text takes what main's takes. Not run: rule 45 by the whole hook, owed on the last head. Net code lines over main: 54 in, 6 out.

## The second round, 31106175578dc9bb7109b282fc234616584d1e21 (#3032), its three commits put on main a68d27d4: READY TO LAND

Both findings are done; role_guard.py is byte for byte the second mend. The 265 rows: 21 of the 176 starts are let through, the kinds that the plan's
limits name, and none of the 89 others is refused.

THE KILL RULE reads by the same new word, so it has a table of its own, 72 rows, each run on a private server: nothing that main refuses is let through,
8 stops that main lets through are refused, and one shape that tmux itself rejects is refused as well.

LOW, older than the piece, for one of its own: a kind of text that the kill rule still cuts short, on main and here. Its form is on the Board alone.

Run: the suite, 892 collected, 892 passed, none skipped; p1 to p23, s27 and l18, each RED at its own rule; the 265 forms cut at every character, 24,214
texts, no fault; the first project's 1,933 commands with tmux or wezterm by the changed rule, 0 changed; rule 45 by
the whole hook on all 58,757 commands of ours, 0 changed, the same word for word, main's side of this morning used again.
Not run: a popup, which needs a terminal attached; WezTerm; another machine's tmux; Linux. Net code lines over main: 59 in, 7 out.
