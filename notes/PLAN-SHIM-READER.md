# Plan: the shim's own reader keeps up with the guard's

mishmeret-builder, 2026-12-27. One small piece, the operator's #2955 from the verifier's #2954. The forms are on the
Board alone (#2157) until this is in every project's shim, so this plan names kinds.

## The case

While a project's pin has no folder, its shim lets reads inside the clone pass and refuses the rest
(PLAN-MISSING-PIN.md). It reads the config's list of secrets by itself, and is held to pass nothing that the guard
refuses. The secrets piece (PLAN-SECRETS.md) taught the guard a new kind of entry and paths that no config lists, and
the shim was left behind on both. Its test did not show it: it gives both readers one listed file, of the old kind.

ITS REACH is a secret, in a state that is rare: a missing pin, and a file in the clone put there by hand. None is known:
no file that the three projects track has the shape. It is built because a project takes the new kind of entry at its
next pin move, and what the old kind refused would then pass.

## What to build

In `_reads_pass`, two changes:
1. An entry of the new kind is read as the guard reads it, with what stands in it.
2. The last check asks one thing of the file itself in place of comparing it with each listed one. So it needs no list,
   and covers the paths that no config holds.

## Not built, and why

- The guard's own list in the shim: it lives in the pin, which is what is missing.
- A walk of the clone for a Grep of a folder: the guard does not make it either (docs/REFERENCE.md says so).

## After the landing

EACH PROJECT KEEPS ITS OWN COPY of the shim, and the setup never replaces one. The change reaches a project when its
operator puts these lines in its copy; the pin's move alone does not bring it. The operator is told, with the lines.

## Files

- `mishmeret/project_shim.py`, `tests/test_project_shim.py`.
- `notes/missing-pin/mutations.json`, one row more; its p7, p8 and p9 re-pointed in the drill's overrides (Board #80 A).
- docs/REFERENCE.md, "A missing pin": after every project's shim has it.

## Its limits

- Item 2 refuses a harmless file of that shape too. A tool that fills a folder of packages may make such files; no
  project tracks one.
- A neighbor project's list is not read: item 2 covers the shape above for it, and nothing else.
