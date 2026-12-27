# Plan: the skills' linker makes no folder of an option

mishmeret-builder, 2026-12-27. The second of the operator's #2974, reported by the first project.

## The case

`link_skills.py --help` made a folder named `--help` where it was run, with `.claude/skills/` and `.claude/briefs/` in it:
the tool takes its first word as the tree to link. One report, from the first project; the record was not counted. A
mistyped folder's name is the same fault: the folder is made, and the start's tree is left unlinked with nothing said.

## What to build

In `main()` of `link_skills.py`:
1. a first word that begins with `-`, other than `--pi` alone, prints the tool's own text and touches nothing;
2. a folder that is not there is said on stderr, `skills: not linked - FileNotFoundError`, and is not made.

Both exit 0, as every fault of the tool does: it never stops a start.

## Not built, and why

- argparse: two forms, and an error of its own would stop a start.
- The other tools' `--help`: not looked at here.

## Files

- `mishmeret/link_skills.py`, `tests/test_shipped_skills.py`, `notes/link-help/mutations.json`,
  `.claude/skills/mutation-drill/manifest.json`.

## Its limits

- A tree whose name begins with `-` is given as `./-name`.
