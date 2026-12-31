# Plan: a new project from the README

mishmeret-builder, 2026-12-31. Board #232 A, the third fix (the full audit's 4b-M4, which is 4d-M1). Its prototype
was f270a567; revised after its review (#3136, READY ONCE REVISED) and built, `builder-readme-project`, 4cd575e0.

## The case

SCOPE-1.0 asks that an agent with only the README sets up a project and lands a change. The full audit did it on
2026-12-30, at bdcd73b, four roles played through the hooks:

- README's one command gives the guard. The project then has no Board, no landing command and no lane check; a change
  goes to main by a bare `git merge --ff-only`, which any role can make, with no test run and no verdict.
- With the Board and landing parts added to the config by hand and setup run again, as its own message says, setup
  reports "no fault" and writes neither `.claude/land.py` nor `.claude/board/board.py` nor a lane check. From then on
  the guard refuses `git commit` and names a land.py that is not there.
- Wired by hand from Mishmeret's own `.claude/`, all of it worked. No document says to do that.

How often: one run, the audit's. No new project of a stranger's is on record.

## What to build

1. ONE OPTION, `--landing`, of setup_project.py. Without it a new project gets what it gets today: the guard alone stays
   a choice. With it, setup writes also:
   - the config's Board part: `board_dir` beside the main clone and in no repository, a port from the project's name,
     the roles' order and drawing keys;
   - its landing part: the verifier by `--verifier ROLE`, else the operator; the lane check's path; the gate, `tests/`,
     run by the main clone's `.venv/bin/python`, named though it is missing (land.py then says to make it); `planned`,
     the operator, and the `kind` builder for the first other role, one with "builder" in its name before any
     (Measured, 1);
   - the shims `.claude/land.py`, `.claude/board/board.py` and `.claude/board/board_server.py`, and board_hook.py's with
     its entries in settings.json;
   - a starter `.claude/lane_check.py`, which lets every role change every file and says so at each run: which files are
     whose is the project's to write;
   - in the printed steps, the line that starts the Board.
2. A CONFIG THAT HAS THE PARTS GETS THE FILES. A project that added them by hand and runs setup again gets the same, with
   no option. A shim that the project keeps in another folder counts (one keeps land.py in `tools/`). A file of the
   project's own is kept and said, as today. The printed `git add` holds the config that was changed by hand: without
   it each worktree has the shims and the old config (4d-L2, on this piece's own path).
   For a kept config that lacks a part, `--landing` prints the fields that config lacks and each role's keys, by its
   name; what the pin would refuse is said and not printed.
3. THE README, "Your own project": the command with `--landing --sessions`, then the lines of a first change - the
   commit, the verifier's READY TO LAND, the landing - and what the gate needs (pytest in `.venv`), and that a
   person starts each role. The guard alone comes after it.

## Measured on the prototype

`test_the_readmes_own_lines_set_up_a_project_and_land_a_change` reads the four commands out of README.md and runs them,
with the steps that setup prints, on a toy project in a new folder with a HOME of its own. Each role's line is judged
first by the project's own hook. From the setup to a change on main: every line passes, in 4 s. A landing with no
verdict is refused, and so is one whose test fails. The Board's page is served and names both roles. A second run of
the setup writes nothing. Run inside my fence, on macOS alone. No model followed the README: the test does.

What the prototype changed in this plan:
1. The draft made the builder `land.planned`. Then its first landing is refused for want of a plan document, which a
   stranger does not have. demo.py names the operator there; so does this.
2. The draft took a port free at that moment. It was one that the system hands out to other programs, and another at each
   run, so a second run called the config changed.
3. With `--landing` alone the config lacks the sessions part, so no brief is written and each role sits idle at its
   start. With `--sessions` too, each role gets its brief's template, the shared core and a first prompt, and setup's
   own check says "no fault". So the README's line has both.

And the build's own mutations found one more: at a pin move the operator alone is named, and `--verifier` was then
refused, since setup judged a new config that it was not going to write. The mend landed with a slip: over a kept
config no argument was judged (#3139, LOW 1). Each is judged again, 7efac042, with the operator in the verifier's place.

## Not in it

Everything that #232 does not name stays frozen. Left for the backlog, each from the same audit:
- 4d-M2: without `--protect`, setup installs no git hook and does not say so.
- 4d-M3: the shim's `.pyc` goes into a commit made by `git add -A`. land.py stages by name, so a project set up with
  `--landing` does not meet it there.
- What a starter brief says beyond the template (#107), the finish parts (#1802), and 4d's LOWs but the second.

## Files

- `mishmeret/setup_project.py`; `README.md`; `docs/REFERENCE.md`, "The guard alone"; `TUTORIAL.md`, where it walks the
  setup
- `tests/test_setup_project.py`
- `notes/readme-project/mutations.json`, and its row in the drill's manifest (Board #80 A)

## Its tests

The README's lines, above: a README that drifts from the code turns it red. Beside it,
`test_a_project_with_the_guard_alone_gains_the_landing_by_what_the_setup_prints`: four roles, the printed parts pasted,
a shim in `tools/`, a lane check of its own, a verifier of its own, no `.venv` at first, to a landed change. One older
test changes: a config with all four parts now gets the Board's plain hook, which hands the brief back, and so no
`--brief` entry.

## Asked at its review, each answered yes (#3136)

1. Whether `--landing` should be setup's default and the guard alone the option. I say no: the projects that run setup
   again at a pin move would be offered parts that they did not ask for.
2. The operator as `land.planned` makes it a builder by kind too, so its brief names the builder's section as well as its
   own. The other way is a landing part whose `planned` may be left out, a change to config.py, land.py and the guard.
   I say the first: it is demo.py's, and no code of the gate changes.
3. The toy's roles are its operator and its builder, so the operator is its verifier. SCOPE-1.0 asks no more.

## What a project brings at its pin move

Nothing in its config. One that runs setup again with the Board's part in its config, and without the Board's hook in its
settings.json, is given that hook.
