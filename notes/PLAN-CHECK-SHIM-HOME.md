# Plan: the taught line for a check names the project's shim in either home

mishmeret-builder, 2026-12-27. One small piece, #1204 with what is left of #998, its turn set by the operator (#2951).

## The case

The refusals of a piped check and of a check whose status is lost print the check as the wrapper's line, naming the
project's `check.py` where it has one. The guard looked for it in `.claude/` alone. The first project keeps its shims in
`.mishmeret/`, and since #1204 was sent it has a `check.py` there, tracked: its roles are taught the pin's own path, with
the commit's forty characters, and not the short one. The line taught does run, so this is a longer line, not a fault.

Two comments still name the config's old home as the only one (#998): `role_guard.py` and `land.py`. The two in
`config.py` were put right since.

## What to build

1. `wrapped()` takes the first that is a file: `.mishmeret/check.py`, `.claude/check.py`, the `check.py` beside the
   guard. The order is the one in which the config itself is found.
2. The two comments name `.mishmeret/config.json`.

## Not built, and why

- The words in `.claude/*.py` of this repository's main clone (#998's first part): those files are the operator's, and
  their config is in the old home, so the words are true there.

## Files

- `mishmeret/role_guard.py`, `mishmeret/land.py` (a comment), `tests/test_guard.py`, `docs/REFERENCE.md` (one line).
- `notes/check-wrapper/guard-mutations.json`, two rows more; its g17 re-pointed in the drill's overrides (Board #80 A).

## Its limits

- A project whose shims sit in a third folder is taught the pin's path, as before.
- No decision of the guard changes: only the words of two refusals. So the record was not run again.
