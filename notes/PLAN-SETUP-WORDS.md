# Plan: what a new project is told, and a version number

mishmeret-builder, 2027-01-01. Board #244 A, its items 2, 3, 4 and 6 (the full audit's 4d-M3, 4b-M3 and 4d-M2), with
#3144's two NITS. Plan and build go to the verifier together.

## The case

Each was run by the audit on a project set up from the README, and is run again here as a test.

- **Bytecode (4d-M3, d4m3.py).** The first guarded call leaves `.claude/__pycache__/` in each tree. A role's `git add -A`
  commits it, and the next role's merge aborts on its own copy. Of 24 of the reviewer's repositories, 14 do not ignore
  it. My toy project's tests could not see it: their environment had Python's bytecode turned off.
- **`.claude/` ignored (4b-M3, s2.py).** The printed `git add` stops, the commit after it goes through, and the role's
  worktree has no hook. Nothing says so. Two of the reviewer's project folders ignore `.claude/`.
- **Git's hooks (4d-M2, d4.py).** The README's setup installs neither the ref hook nor the push hook, and does not say
  so. A builder's Python script pushed main.
- **No version number.** SCOPE-1.0.md asks for one.
- **Code lands as notes in a new project (Board #245 A, given in my pane on 2027-01-01).** Mine, from #232: the starter
  lane check that setup writes read no `--doc-only`, and a notes landing meets no gate and no verdict. On a toy set up
  by the README's lines, a change whose test fails reached main as notes. Found while writing #244's tests.

## What to build

1. `__pycache__/` in the `.gitignore` that setup writes, unless the project's own lines ignore bytecode in every folder
   already (git is asked, without the user's own global file, which another machine has not).
2. Before the steps, a warning where git ignores any file that setup writes: what follows from it, and the line to take
   out, as git names it. In the dry run too.
3. In the README, that the setup installs neither hook, and the option that brings both. REFERENCE.md says the same.
4. `VERSION` at the root, `1.0.0`, and the README's rule for it: the first number where a project must change its config
   or settings at the pin move, the second for something new, the third for a mend; main carries the next release's
   number, and the release is the operator's tag on the reviewer's word. Nothing reads it: a project pins a commit.
5. #3144's NITS: a test that gives `--verifier` to a new project, and a space in a test. #3152's: an import in a test.
6. The starter lane check refuses, under `--doc-only`, any file that is not a `.md`, staged or in the range; a file
   renamed to a `.md` counts under its old name too. Where git cannot answer, it fails, so nothing passes.

7. After #3171:
   - The steps name what this run wrote and, now, what an earlier run wrote that is not committed yet. Without it, the
     warning of item 2 led to worktrees with no guard: take the line out, run the setup again, and no `git add` was
     printed.
   - A file that a `!` line lets in is not called ignored, in the warning and for the bytecode's line.
   - The starter lane check counts a submodule whatever git's settings say. Its failing where git fails, and the user's
     own ignore file being left out, have their tests.

#245 was wider than its case: land.py asks the same lane check about each commit made after the verdict, so with the
old starter, code committed after READY TO LAND landed unread too. Item 6 closes both.

## Not in it

- Setup still goes on, and prints its steps, for a project that ignores `.claude/`: #244 asks for a warning.
- The hooks are not installed by default: that refuses where another hook or `core.hooksPath` is there (V-4.md).
- demo.py's own lane check, which passes everything: its project is thrown away, and lands code alone.

## Files

- `mishmeret/setup_project.py`, `README.md`, `docs/REFERENCE.md`, `VERSION`
- `tests/test_setup_project.py`, `tests/test_readme_counts.py`
- `mishmeret/board_server.py` and `tests/test_board.py`: #3159's LOW 1 and NIT 1 on the first landing (PLAN-DRAFTS.md)
- `tests/test_hand.py`: #3152
- `notes/setup-words/mutations.json` and its row in the drill's manifest (Board #80 A)

## Its tests

`..._readmes_own_lines_...` with the caller's `PYTHON...` variables out: each tree clean after its hooks ran, and after
`git add -A`. `..._installs_neither_of_gits_hooks_and_its_option_both`: the option read out of the README; a script's
push goes through without it, and is refused with it. `..._ignores_the_guards_files_is_told_...`: the warning, and the
hook in the worktree once the line is out. `..._verifier_is_a_role_of_its_own_...`, and the version's. The README's own
lines go on to notes: code is refused as such at the commit and at the landing, renamed too, and a document lands. 16
rows, each red, and r13 of notes/readme-project, moved to the line that took the place of its own.

## What a project brings at its pin move

Nothing, but for a project that kept the starter lane check as it was written before this: setup never replaces a
project's file, so it copies the new one or writes its own. I know of none. A later run of setup adds `__pycache__/` to the `.gitignore` of a project that does not ignore it.
