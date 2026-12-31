# Plan: a new project from the README

mishmeret-builder, 2026-12-31. Board #232 A, the third fix (the full audit's 4b-M4, which is 4d-M1). A DRAFT: nothing is
built, no prototype is run, and it is not sent for review. Its turn: after "Not pressed" beside the pointer (#237 A).

## The case

SCOPE-1.0 asks that an agent with only the README sets up a project and lands a change. The full audit did it on
2026-12-30, at bdcd73b, four roles played through the hooks:

- README's one command gives the guard. The project then has no Board, no landing command and no lane check; a change
  goes to main by a bare `git merge --ff-only`, which any role can make, with no test run and no verdict.
- With the Board and landing parts added to the config by hand and setup run again, as its own message says, setup
  reports "no fault" and writes neither `.claude/land.py` nor `.claude/board/board.py` nor a lane check. From then on the
  guard refuses `git commit` and names a land.py that is not there.
- Wired by hand from Mishmeret's own `.claude/`, all of it worked. No document says to do that.

How often: one run, the audit's. No new project of a stranger's is on record.

## What to build

1. ONE OPTION, `--landing`, of setup_project.py. Without it setup does what it does today: the guard alone stays a choice.
   With it, setup writes also:
   - the config's Board part: `board_dir` beside the main clone and in no repository, a port that is free, the roles'
     order and drawing keys;
   - its landing part: the verifier by `--verifier ROLE`, else the operator; the first `--role` as the role whose plan is
     named; the lane check's path; the gate, `tests/`;
   - the shims `.claude/land.py`, `.claude/board/board.py` and `.claude/board/board_server.py`, and board_hook.py's with
     its entries in settings.json;
   - a starter `.claude/lane_check.py`, which lets every role change every file and says so at each run: which files are
     whose is the project's to write;
   - in the printed steps, the line that starts the Board.
2. A CONFIG THAT HAS THE PARTS GETS THE SHIMS. A project that added them by hand and runs setup again gets the same files,
   with no option. A file of the project's own is kept and said, as today.
3. THE README, Getting started: the command with `--landing`, then the lines of a first change - the commit, the
   verifier's READY TO LAND, the landing - and what the gate needs (pytest). The guard alone comes after it.

## Not in it

Everything that #232 does not name stays frozen. Left for the backlog, each from the same audit:
- 4d-M2: without `--protect`, setup installs no git hook and does not say so.
- 4d-M3: the shim's `.pyc` goes into a commit made by `git add -A`. land.py stages by name, so a project set up with
  `--landing` does not meet it there.
- The starter briefs (#107) and the finish parts (#1802), and 4d's six LOWs.

## To be measured on a prototype

The audit's run again, in a new folder with a HOME of its own, following the README's lines and nothing else: from the
setup to a change on main through the gate. Each line that fails, or that needs something the README does not say, is
counted; the build is right when there is none. Then the same with a test that fails, and with no verdict: both are
refused.

## Files

- `mishmeret/setup_project.py`; `README.md`; `docs/REFERENCE.md`, "The guard alone"; `TUTORIAL.md`, where it walks the setup
- `tests/test_setup_project.py`
- `notes/readme-project/mutations.json`, and its row in the drill's manifest (Board #80 A)

## Its tests

THE README'S OWN LINES ARE THE TEST: it reads the commands out of README.md and runs them on a toy project in a new
folder, to a change on main; so a README that drifts from the code turns it red. Beside it: a landing with no verdict and
one with a red test are refused; a second run of setup writes nothing; a project's own file is kept; a config with the
parts gets the shims without the option; without `--landing` the files are today's.

## To ask at its review

Whether `--landing` should be setup's default and the guard alone the option. The draft says no: the projects that run
setup again at a pin move would be offered parts that they did not ask for.

## What a project brings at its pin move

Nothing.
