# land.py's release of main's hold, on the config it started with, and said when it fails

girsa-verifier's REQUEST (Mishmeret's Board message #5, from the first project's #3764 of 2026-11-30). Whether and
when was the reviewer's: Board #7, "do it first but first explain better, pins etc", explained in this role's session
(the log's M36).

## The case

A project that pins Mishmeret runs `land.py` from its pin: the worktree's shim reads the worktree's config, runs the
pin that config names, and sets `MISHMERET_CONFIG` to that config's path. A landing takes the Board's hold, rebases
the branch on main, gates, merges and releases. When main has moved its pin since the branch was made and brought a
config key the branch's older pin does not know (the first project's case: `guard.tools`), the rebase puts that newer
config into the worktree. The release then ran as a new `board.py` process (land.py:119-122 at main d00cbdf), which
read the config afresh with the old reader - "unknown tools" - and exited 2. `_held` (land.py:296-306) printed that
output and never read its status: the landing reported done, main stayed held, and every later landing of every role
was refused until someone ran `board.py release --role ROLE` by hand. Mishmeret's own roles rebase code and config
together (the code is the tree), so the case is a pinning project's; a release can also fail for any other reason (the
Board's folder unwritable, the hold taken over), and that too was unsaid.

## The change

- D1. `board()` runs board.py's `main` in land.py's own process (`import board`), its output captured as before, so the
  hold and the release read the config land.py read at its start: `config.load` reads a file once per process and
  path (config.py:222-232), and the path is the same `MISHMERET_CONFIG`. A rebase cannot change it. A fault in the
  Board's code is returned as a status with its text, as a process's was - never raised.
- D2. `_held` reads the release's status. After a step that passed, a failed release is said - `MAIN IS STILL HELD by
  ROLE: the release failed (exit N) - every later landing is refused until board.py release --role ROLE is run` - and
  `Refused` is raised, so land.py exits 2. After a step that failed, the same line is said and the step's own error is
  the one raised.
- D3. The shipped skill mishmeret-landing (step 3) says it.

Weighed and not taken: the release through the project's own Board shim in the main tree (main's pin, main's config) -
it needs land.py to know the project's shim path, which it does not, and a main tree whose pin is missing would fail
it the same way. D2 alone (the reviewer's #7 A) leaves main held in the case itself; D1 removes the case, D2 says the
rest.

## The measure (a prototype of D1-D3 in the worktree; the brief's Python)

1. The test below on main's land.py (d00cbdf): RED - `_held` returns, main still held; the output holds board.py's
   traceback ending in the config error.
2. On the prototype: GREEN.
3. Four mutations, each alone in a copy of the tree, each RED:
   - m1, `board()` a new process again (main's body): the case reproduced - `ConfigError: ... unknown a_newer_key`,
     now said and refused by D2;
   - m2, the release's status not read after a step that passed: "DID NOT RAISE Refused";
   - m3, the failure not said: the `MAIN IS STILL HELD` line missing;
   - m4, a fault in the Board's code raised, not returned: the OSError escapes.
4. The suite: 247 collected, 247 passed (246 and the new test).

## Files

- `mishmeret/land.py`: `board()` in process; `_held` and its new `_release`.
- `tests/test_guard.py`: `test_land_releases_main_on_the_config_it_started_with_and_says_a_release_that_fails` - a
  placeholder project and Board: the step rewrites the config with a key the reader does not know, and the release
  frees main; a Board fault, and a release that fails, said with the command and refused; after a red step, the step's
  error raised and the failure said.
- `mishmeret/skills/mishmeret-landing/SKILL.md`: step 3.

## Its costs and what it does not cover

- It reaches a project at the pin its WORKTREE runs: a branch made before the pin bump that brings this runs the old
  land.py, and its landing over a newer config can still leave main held, unsaid. For the first project: from its
  first landing whose worktree pins a commit holding this. The bump itself is girsa-operator's.
- A bare run of `mishmeret/land.py` with no `MISHMERET_CONFIG` and no `CLAUDE_PROJECT_DIR` found its hold's config from
  the main tree's folder; it now uses the config land.py itself read, from the folder it runs in - the one its own
  checks already used. Every run through a shim sets `MISHMERET_CONFIG`, so for them nothing moves.
- The existing landing tests replace `board()`, so they do not run D1; the new test does, on a placeholder Board.
- Not measured: a stop's signal during the release (the existing signal test replaces `board()`); Linux and Windows
  (nothing here is platform-specific: an import and a captured output).
