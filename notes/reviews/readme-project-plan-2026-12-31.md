# A new project from the README: the plan's review (#3135)

mishmeret-verifier, 2026-12-31. notes/PLAN-README-PROJECT.md at 6601b2e5 (Board #232 A, the third fix; the full audit's 4b-M4 = 4d-M1), with its prototype `builder-readme-project` at
f270a56777859eaa76262e4a5210ee7d2e6b4131, one commit on 37e597c8.

**READY ONCE REVISED**: two MEDIUM, three LOW, two NITS, three NOTES. The way a stranger takes works. Both MEDIUMS are in what a project that is there already is told to do. All four mends in code
were run together on a copy: 11 lines in, 6 out, setup's own 9 tests green.

## The case

It occurs. Run again at main's 37e597c8: a toy set up with `--sessions`, the two parts put into its config by hand, setup run again. It says "no fault" and writes no land.py, no board.py and
no lane check; from then on the guard refuses the builder's `git commit` and names a land.py that is not there. SCOPE-1.0 asks for it and #232 names it as blocking 1.0.

## What was run

- THE README, FOLLOWED BY HAND, outside a fence, in new folders with a HOME of their own: the setup, each step it prints, each role's call judged first by every hook that the toy's own
  settings.json names (as the audit did; no real session). Its test imports the code, as most do. The change reached main.
- THE WHOLE SUITE at the prototype, on a copy, outside a fence: 941 collected, 941 passed, none skipped.
- SETUP ON THE TWO REAL PROJECTS, dry, from copies of their tracked files (the first project's 2152dbe8e, norm's 9234652): with no option, and with `--sessions`, it says word for word what
  main's says, but for the pin. So a pin move brings neither of them anything.

## The table (R65's form; the rows written before the prototype was run)

Sources: the audit's list of guesses in 4d's report; git's, venv's and pytest's own documents; config.py's tables.

| form | what happens |
|---|---|
| README as it says; `master` for `main`; a project's name with a space; Mishmeret elsewhere, by `MISHMERET_DIR`; `.venv` not ignored | a landed change, each |
| no verdict; `git commit` and `git merge` by hand | refused, each with the command to run |
| the message's file written with the Write tool, app.py with Edit, by the builder | pass |
| each hook event of settings.json, both roles; the files each brief names, after the start's link step | exit 0; all there |
| no tests | red at the commit: "no tests ran" |
| no `.venv`, or one made after the setup | red at the commit, "No module named pytest", for good: LOW 1 |
| a session with no role | refused by land.py and by the guard: LOW 2 |
| `--verifier` a role of its own; one that is no role; with no `--landing` | a landed change; refused, nothing written; refused |
| a role under pi; three roles, the builder second | set up; the builder's section goes to the other: LOW 3 |
| `--landing` alone; the guard alone; `--sessions` alone | a landed change, no briefs, said; the last two write what main's do, but for the pin |
| the parts by hand, no option | the files are written, the config is not in the printed commit: MEDIUM 1 |
| a config with no parts, or one of them, and `--landing` | what it prints breaks the config: MEDIUM 2 |
| land.py's shim in `tools/`, tracked; the shim in `.mishmeret/`; a lane check or a land.py of its own | not written twice; land.py beside the shim, and it runs; kept, and the land.py said |

## Findings

- **MEDIUM 1, item 2 stops one step short: the printed commit leaves the config out.** A project adds the parts by hand and runs setup again, as the audit did. The files are written; the
  printed `git add` names them and not `.mishmeret/config.json`, which is "KEPT". The steps followed, the builder's worktree has the shims and the old config: land.py stops with a traceback, "this
  project's config has no landing part". This is 4d-L2, which the plan leaves out with the LOWs, but it stands on this piece's own path. If never fixed: the case of the audit still ends without
  a landing. The mend, run: a config that git tracks and that differs from its last commit (`git ls-files -m`) joins the files to add. The printed steps alone then led to a landed change.
- **MEDIUM 2, `main`: what `--landing` prints for a kept config is not what that config lacks.** It says "Add these fields to it" and prints the parts of a new project. On norm, which has a
  Board and no landing part: another `board_dir`, another port (8452 becomes 27323), a `page_order` of the operator alone, and `roles` with the operator alone, since a run at a pin move names no
  other. Pasted as told, the config names another folder than the one that holds the Board's record (read, not run on norm), and the builder is no role: on a toy, `board.py send --to builder` was refused. `python` is not printed at all, so the
  gate finds no pytest. If never fixed: the first project that takes `--landing` later loses its roles by doing what it is told. root_scripts does it right for the sessions part, a role's
  missing keys by its name (R5). The mend, run: `add_landing` on a copy of the KEPT config; print the fields that it lacks, and each role's missing keys. Norm then gets `land`, `python` and its
  builder's `kind`, and the toy landed a change.
- LOW 1, `add_landing`: `python` is written only where `.venv` is there at the setup. Without it nothing is said; the commit is red with "No module named pytest"; a `.venv` made then is not taken up,
  since the config is kept. That is the silent fall-back which land.py's `project_python` was written against (#102). If never fixed: a stranger who makes `.venv` second is stuck, and nothing said
  names the config's `python`. The mend, run, is less code: always name `.venv/bin/python`. land.py then says "is not there to run: make it", and once it was made the change landed.
- LOW 2, README: the last two steps are a person's. An agent that has only the README runs the setup, and then its own session has no role: land.py refuses it, the guard refuses it the
  role's name, and refuses it `claude --agent builder` too. That is as designed, and each refusal says so; the README does not. If never fixed: the reader SCOPE-1.0 names stops there and does not
  know that it is right to. One sentence: the person starts each role, in a terminal of its own, by the two lines that setup prints.
- LOW 3, `add_landing`: the builder's section goes to the first role after the operator and the verifier. With `--role writer=... --role builder=...` the writer is told to build and the builder's
  brief names no section of its own. The mend, run: one whose name holds "builder" comes first.
- NIT 1: README's new paragraphs have a line of 152 and one of 154 characters, setup's docstring one of 209; in the test, `git("rm","-q"` and `plain =clone(` lost a space.
- NIT 2: `sessions_part`'s docstring and REFERENCE's "No Board part is written" are true only without `--landing`.
- NOTE 1 (R5), no change asked: demo.py's `build` puts the same parts into a config by its own lines and writes a lane check of its own. With `--landing` it needs neither, but for its port and folder.
  Not tried; at the demo's next touch.
- NOTE 2: where two sessions work with no watch, `send` tells each to tell the other. README's lines leave that to the person. Enough for a first change.
- NOTE 3: no model has followed the README, here or in the builder's run. SCOPE's sentence is about one. A real builder's session and a real operator's, started by the reviewer on a toy, would show it.

## The questions

1. `--landing` an option: yes. A pin move's run then changes nothing for either project (above).
2. The operator as `land.planned`: yes. `planned` is read by land.py, hand.py, the guard and config.py, and the other way touches them. Its cost is as the plan says: the operator's brief names three
   sections, the builder's among them.
3. The operator as the toy's verifier: yes. A verifier of its own was run too, and works.
4. What is left out: 4d-M2, 4d-M3, #107, #1802 and five of the LOWs, yes; #232 names M1 alone. 4d-L2 is MEDIUM 1 and comes in. 4d-M3's file lay untracked in the main clone of one toy, and did
   not stop the landing.

## For the build

- The tests of "Not built yet", and one for each of MEDIUM 1 and 2 and LOW 1.
- Mutations: each shim's text; one of the five events left out; the kept lane check written over; the shim in another folder not counted; the port at random; `planned` the builder; the config left
  out of the printed files; the printed part taken from a new config.
- Read and not a finding: the five events, their timeouts and matcher are those of Mishmeret's own settings.json; `Stop`, which runs finish_hook.py, is #1802's.

Not run: a real session, launchd, tmux, the watch, a pi session, Linux, the push hook, the printed server step (`--help` alone; the builder's test serves the page).
