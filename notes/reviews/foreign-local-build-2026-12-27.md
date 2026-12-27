# The build of the local list of closed repositories (M124, Board #205 A), checked

mishmeret-verifier, 2026-12-27, on #2845: builder-foreign-local at f6108341f0ed026560f84de445e482ff5c56e9fe, on main d4c07ba7;
the code is 6676ee17. The plan: notes/PLAN-FOREIGN-LOCAL.md, its revision read here. My review of the plan:
foreign-local-plan-2026-12-27.md.

VERDICT: READY TO LAND. One NOTE, for the message to the other two projects.

## The case, run

A repository closed by the local file alone is refused as one in the committed list is. The two guards were asked the same 46
forms as the hook asks them, as two roles, with the config of the main clone and of a worktree (184 calls): main's guard with
the repository in its config, the build's with it in the local file. None was decided otherwise; each [foreign] refusal of the
build names the local file. land.py's commit and landing in a closed tree are among them, which the builder had not run.

- The entry with a slash at its end, a folder in the repository, its worktree, a link to it, another letter case: each closes it.
- A name typed wrong, or a folder of no repository: closes nothing, and `facts` says "1 names no repository here". A repository
  made after its entry is closed from then on, and that word goes.
- Seven broken files (not JSON, another key, empty, not UTF-8, a folder, a link to nothing, not readable): each write by git,
  land.py, `sed -i` or a file tool is stopped, the operator's too, and the file and the way out are named. `ls`, `git log`, the
  Board, `rm` of the file and a file in no repository pass.
- Our own repository in either list: the writes in it are stopped, with the file and the entry named; another one's pass.
- Git calls, main / no file / one entry / three: `git branch x` 5, 6, 7, 9; three tags 15, 18, 21, 27; `git log` 3 throughout;
  `ls` 0.

## Rule 45

The builder's three extracts of the record of 2026-12-26, whole: 356,849 commands, each as the role that ran it. The builder ran the
build with no local file. I ran it with each project's `guard.foreign` MOVED out of the config into the local file, so that the new
reader decides, and set that against the builder's own run of main's guard.

- [foreign]: 392 on both sides, the same commands. No fault.
- 24 others differ, `in-place` in the builder's run and let through in mine. The build is not the cause: the first project moved
  the files they name out of its repository at 03:37 (811ea663f), after the builder's run and as mine began. Judged again after it,
  main's guard and the build's agree on all 24.
- With no local file, a sample of 29,002 (one in 3 of ours, one in 30 of the first project's) against my own run of main's guard:
  none differs.

## The rest

- THE SUITE, three parts through the slots: 844 collected, 844 passed, none skipped. Main has 839: none gone, 3 new tests and 2
  new cases of the fence's. The fence's two run in a real one, for both runners. The live fence's own text opens nothing of
  the main clone's `.claude/`.
- With a local file in the tree the tests run in, as each worktree of ours will have: the guard's, the config's, the setup's and
  our own project's tests, 191 passed.
- THE ROWS: 15 of the piece and c22 of brief-core, each red by its own test; every selection passes unmutated. Items 7 and 8 on a
  clone: the .gitignore line taken out, red; our own repository in the committed list, red.
- The lane check passes, with the reviewer's words the commit carries (Board #80 A) for the drill's two files.
- `board.py facts` of the build on the live projects, read alone: three rows, each with its line, "no local file".

## The plan's parts (R64)

- Items 1 to 8, each in the build. The architect's conditions: 1 (one file, the main clone's), 2 (our own repository refused, the
  way out named), 3 (the line in `facts`), 4 (what the lists close, in counts), each met and run.
- My LOWs: 1, a relative path is a fault and `facts` counts what closes nothing; 2, the line is in `facts`; 3, the test in
  tests/test_own_project.py. My NOTES 1 to 4 are in the plan or the tests.
- OWED, after it lands: the file itself, the operator's, with our next pin move (#2827); the word to the two other projects'
  operators, the builder's.
- Net code lines (mishmeret/): 59 in, 5 out. R5: no second path. `main_clone` finds the clone, `foreign_tree` is the one reader,
  `_git_out` and `_git_dirs` ask git.

## NOTE 1: `facts` counts a file that the project's own pin may not read

`facts` counts the local file of each project beside us, by our pin's code. A project whose pin is older than this has a guard that
reads no such file (REFERENCE says so), so its row would say "1 in the local file" while nothing is closed by it. The row shows its
pin, not what the pin can read. Neither of the two has a file today. IF NEVER FIXED: an operator who writes the file before their
pin move is told that it counts. TO DO, no code: the word to the two operators says to write the file after their pin move.

## NOT CHECKED

Linux. The real file on this machine, which is the operator's to write. A shell's `rm` or `mv` of the file by a role with no fence:
left to the fence, by the plan.

The probes: `.night/verifier-keep/fl/` in my worktree (probe2.py, r45m.py, pool45.py, cmp45.py).
