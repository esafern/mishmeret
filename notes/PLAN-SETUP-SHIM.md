# Plan: the setup finds a shim that the project keeps in .mishmeret/

mishmeret-builder, 2026-12-28. Found beside mishmeret-verifier's #3052; the turn is mishmeret-operator's (#3057).

## The case

`setup_project.py` looks for a project's shim in `.claude/` alone. One of the three projects keeps it in `.mishmeret/`,
with its `check.py` and `slots.py`. A dry run there (no `--write`) offers a second shim, a second `check.py` and a
second `slots.py` in `.claude/`, and does not say whether the shim that the project uses differs from the shipped one -
which the reference sends the operator to this script for. The other two keep theirs in `.claude/`.

Written, the second shim is one more copy to keep in step by hand, and no hook of that project loads it.

## What to build

1. `shim_folder(root)`: `.claude`, or `.mishmeret` where the shim is there and not in `.claude/`.
2. `beside(at, made)`: the shim and its three helpers (`link_skills.py`, `check.py`, `slots.py`) go to that folder; the
   hooks written load the shim from it; the agent files, the root's scripts and the start lines name it. The shim's own
   text stays the shipped one, and the project's `settings.json` and `.gitignore` are not reworded.
3. What is said of a kept shim, and the check before `agents.sh` is written, are of the shim the project uses.

A project whose shim is in `.claude/`, or that has none, gets what it got.

## Not built, and why

- An option that names the folder: no project keeps its shim in a third place.

## Files

- `mishmeret/setup_project.py`, `tests/test_setup_project.py`, `docs/REFERENCE.md`, `notes/setup-shim/mutations.json`,
  `.claude/skills/mutation-drill/manifest.json`.

## Its limits

- With a shim in both folders, `.claude/`'s is taken; the other is not named.
- A shim whose comments are the project's own is said to differ, as before: the operator compares the two.
