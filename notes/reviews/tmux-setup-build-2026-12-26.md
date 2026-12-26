# A new project's own tmux server, written by the setup script: READY TO LAND

mishmeret-verifier, 2026-12-26. Branch builder-setup-socket at ea58704fd924f463854d5fa8e04c71b694224507 (#2781), from main
dec16c68: LOW 2 and note 1 of tmux-socket-build-2026-12-26.md (#2778).

**Verdict: READY TO LAND**, no finding on what it changes. One MEDIUM and one LOW found beside it, both on main before this
branch: a piece of their own.

## Run, on copies at that head

- **The suite**, 809 tests in four parts at once: 808 passed, none skipped, and 1 failed by my split, not by the code (the LOW
  below). That test passes alone, and with tests/test_shipped_core.py before it, as in the whole suite's order. The names are
  main's 809, none gone and none new.
- **Mutations.** Every stored row on setup_project.py: 44 RED of 44, the four new ones and the two pointed again among them. Mine:
  2 RED of 3. The GREEN takes the quotes from the key `knows` looks for: the answer is the same at each of the 51 commits below, so
  it asks nothing today.
- **THE CASE, RUN**: a placeholder project set up by the documented command (`--sessions --write`), then its own root's
  `agents.sh`, on a tmux folder of its own, a stub for claude. The builder had not started one. With the Board part added by
  hand (the MEDIUM below): at this head the config names `tmux_socket` "the-book", and both panes are on that server, none on
  the default one. With `--commit` at ee4742b9, which refuses the key: no key, and the panes on the default server.
- **`knows`, where the builder said to look**: over the 51 commits up to this head that changed config.py, its answer for
  `tmux_socket` and for `handover` is what that commit's own FIELDS say, each time. A commit that is not there: not known, so
  no key, the safe side. The case of a key named in a comment alone is on no commit; nothing to build.
- **LOW 1's words on main** (4a72af9a), the reference and the plan: the order of my trial, who types what, and why. Read whole;
  no finding.
- **The lane check**: the drill's two files alone, by Board #80 A. Every stored row found once: 1,899 by my count.

## MEDIUM, NOT THIS PIECE'S: a project set up with --sessions starts no role until it has a Board

`bash agents.sh` in the project as the setup leaves it: "role_sessions.py failed (rc 1) - nothing started", over a ConfigError,
"this project's config has no board part". The setup says the opposite as it ends: "the config has no Board part ...:
agents.sh starts the roles, but the watch ... needs it"; the reference too names the watch alone.
- SINCE e83dca38 (2026-12-24), found by bisecting the 122 commits after b966259a, the setup's own: role_usage's `_files`
  imports board.py for one name's reading, and board.py reads the config's `budget` at its import. `resumable` imports it too.
- IT ESCAPED THIS ROLE: V482 passed that round. No test runs the root's agents.sh of a project that the setup wrote; the
  setup's own test stops at `config.py --shell`. Its row in ESCAPES.md is due when the mend lands (R7).
- WHO MEETS IT: the next new project, at its first start. The three live projects each have a Board part, read in their configs.
  The guard answers as it should with no Board part (five calls asked).
- THE MEND, TRIED on a copy: board.py's `BUDGET_WARN` read only where the config has a `budget`. One line, and the project as
  set up starts both roles on its own server. Its test is this case: the setup's project, its agents.sh behind a stub claude.

## LOW, NOT THIS PIECE'S: a test that fails by the order of the files

tests/test_shipped_skills.py::test_the_core_reaches_a_project_only_with_its_four_parts_at_every_reader fails after
tests/test_own_project.py when no file that imports start_reading_report at its top is collected with them:
`pytest tests/test_own_project.py tests/test_shipped_skills.py`, 1 failed and 22 passed, at dec16c68 as at this head. The report
reads the config's `start_reads` at its import, and test_own_project.py imports it under Mishmeret's own config; the test patches
its CORE_DIR and not its BRIEFS.
- IF NEVER FIXED: a suite split by file, or a run of these two files, goes red with no fault in the code. A run of the whole suite in one
  process collects test_shipped_core.py, which imports the report first; I ran that order with those three files alone.
- THE MEND, TRIED on a copy: BRIEFS patched beside CORE_DIR, from the test's own project config. Both orders pass.

## Not run

- Real Claude Code sessions in the new project: the start's line is not changed here, and V521 ran them on a named server.
- The rows on agents.sh: a comment alone moved, and each row is found once.

## Net

mishmeret/: +23 -14, a function made of an inline read and asked twice (R5: `knows` was there for `handover`). tests: +17 -2.
