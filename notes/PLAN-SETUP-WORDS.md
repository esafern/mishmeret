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

## What to build

1. `__pycache__/` in the `.gitignore` that setup writes, unless the project's own lines ignore bytecode in every folder
   already (git is asked, without the user's own global file, which another machine has not).
2. Before the steps, a warning where git ignores any file that setup writes: what follows from it, and the line to take
   out, as git names it. In the dry run too.
3. In the README, that the setup installs neither hook, and the option that brings both. REFERENCE.md says the same.
4. `VERSION` at the root, `1.0.0`, and the README's rule for it: the first number where a project must change its config
   or settings at the pin move, the second for something new, the third for a mend; main carries the next release's
   number, and the release is the operator's tag on the reviewer's word. Nothing reads it: a project pins a commit.
5. #3144's NITS: a test that gives `--verifier` to a new project, and a space in a test.

## Not in it

- Setup still goes on, and prints its steps, for a project that ignores `.claude/`: #244 asks for a warning.
- The hooks are not installed by default: that refuses where another hook or `core.hooksPath` is there (V-4.md).
- The starter lane check lets code land as notes: asked as Board #245.

## Files

- `mishmeret/setup_project.py`, `README.md`, `docs/REFERENCE.md`, `VERSION`
- `tests/test_setup_project.py`, `tests/test_readme_counts.py`
- `notes/setup-words/mutations.json` and its row in the drill's manifest (Board #80 A)

## Its tests

`..._readmes_own_lines_...` with the caller's `PYTHON...` variables out: each tree clean after its hooks ran, and after
`git add -A`. `..._installs_neither_of_gits_hooks_and_its_option_both`: the option read out of the README; a script's
push goes through without it, and is refused with it. `..._ignores_the_guards_files_is_told_...`: the warning, and the
hook in the worktree once the line is out. `..._verifier_is_a_role_of_its_own_...`, and the version's. 7 rows, each red.

## What a project brings at its pin move

Nothing. A later run of setup adds `__pycache__/` to the `.gitignore` of a project that does not ignore it.
