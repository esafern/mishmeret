# The guard reads through `uv run` (M125, Board #19 A, #204 A), the build checked

mishmeret-verifier, 2026-12-27, on #2849: builder-uv at b77f272cfe7a5eae96825d66cfd462ee040f9559, on main d6ba4141; the code is
9546234f. The plan: notes/PLAN-UV-SUPPORT.md, its revision read here. My review of the plan: uv-support-plan-2026-12-27.md.

VERDICT: READY TO LAND. One LOW and one NIT, neither of which blocks it, are on the Board alone with the verdict.

## The case, run

What the guard refuses bare it refuses behind `uv run`, and it lets through there what it lets through bare.

- THE THREE EFFECTS of the plan's MEDIUM 2, by my first probes, main's guard beside the build's. The 14 forms of a listed script:
  refused, as on main. The seven harmless forms, and 16 more of mine: let through. The guard's own cases behind `uv run`:
  each command that tests/test_guard.py judges, by the same rule, behind `nohup` and behind three forms of `uv run`, one with
  `--directory`. 7,195 judged, 2,844 refused behind `nohup`, and each of those behind all three; 232 had passed at the plan. The
  other way, none behind the two plain forms, and 55 behind `--directory`: 43 of them `env -C` refuses on main too, the words
  being joined again without their quotes. That is the refusing side, and no finding.
- REAL COMMANDS BEHIND IT. The record holds no `uv run`, so its replay says only that nothing else moved. I put 6,000 of its
  commands, about half of them refused by main, behind `nohup` and behind `uv run --no-sync`: 2,916 are refused behind each, for
  the same rule, and none differs either way.
- THE FOLDER (condition 9): seven forms with `--directory` beside `cd`, `env -C`, `sudo -D` or a second uv. Each that ends in the
  main clone is refused; one that starts there and ends in a worktree is refused too, as with `env -C`.
- THE LISTS (condition 10): the build's two are those of `uv help run` in uv 0.13.13, by a reader of my own: 49 names and 47, but
  for `-m`, `--module` and `--`, as agreed.
- A LATER OPTION (condition 12): read both ways, before `run` and after it, quoted too.
- THE TIME: 13 repeated forms, nested folders and later options among them, to 16 repeats: 23 ms at most.

## Rule 45

The builder ran the whole record, 356,849 commands: none decided otherwise. Mine is a sample beside it, both guards at the same
moment. Only 425 of the commands hold the letters `uv` in any spelling, and by reading no other can meet the new code. All 425
and one in 20 of the rest, 18,243 in all: none decided otherwise, no fault.

## The rest

- THE SUITE, three parts through the slots: 849 collected, 849 passed, none skipped. Main has 844: none gone, 5 new.
- THE ROWS: 21 of the piece and three re-pointed, each red by its rule's own test, and each of those tests passes unmutated. In a
  copy with no `.git`, tests/test_visitor.py fails with nothing taken out, on main too, since the demo needs a repository: a
  row's red is read by its test's name, never by the exit alone.
- The lane check passes, with the reviewer's words the commit carries (Board #80 A) for the drill's two files.

## The plan's parts (R64)

- Items 1 to 5 and conditions 8 to 12: in the build. The two rules of "Not built" are not in it (#204 A).
- The two settings, UV_PROJECT_ENVIRONMENT and UV_NO_SYNC, stand together in the plan and in REFERENCE. OWED, after it lands: the
  builder's word to girsa-operator, both together.
- Net code lines: 83 in, 27 out, role_guard.py alone. R5: the loop that `_runs` had became `_uv_run`, which three readers share.

## NOT CHECKED

Linux. Any uv but 0.13.13. `uvx` and `uv tool run`, which the plan leaves unread.

The probes: `.night/verifier-keep/uv/` in my worktree (forms.py, forms2.py, lists.py, record.py, uvreal.sh).
