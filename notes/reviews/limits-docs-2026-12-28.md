# README's Limits and the reference for the audit's guard pieces: the check (#3017)

mishmeret-verifier, 2026-12-28. builder-limits at b06f343ec1dbc01c4e63b8e8cc4a7493c2a548be, one commit on 47f6b031, README.md and docs/REFERENCE.md, no
code: **READY TO LAND**. One LOW and two NITs, of words. It is the owed part of notes/PLAN-TREES-AND-NAMES.md and of the audit's LOWs.

## Does a sentence say more than the guard does

Each form asked of main's guard by every Bash rule the hook runs, in the tests' placeholder project, and asked again of 1a3fa371, the pin of the
first and the third project: the same answers, so the text opens nothing there.

- README, a folder that a command names: 27 forms said not read pass; 11 said read, or left out as read, are refused.
- REFERENCE, a secret's name: 9 said read are refused; of 12 said not read, 11 pass and one, a whole path in `$'...'` with no escape, is refused.
- A tool that carries a file: Artifact as the text says but for NIT 1; a granted tool refuses a listed path.
- tmux: two said read are refused, four said not read pass. The Board's header and setup's two sentences: read in the code.

## Findings

- LOW 1. README ties `export GIT_DIR=...` to a loop; it is read nowhere, as notes/PLAN-GUARD-KEYWORDS.md:216 says. Run on a scratch repository.
- NIT 1. REFERENCE, a carrying tool: a listed folder given as itself passes, where the text says "a listed path" is refused.
- NIT 2. README's list lacks `~+` before a path.

Run: tests/test_readme_counts.py and tests/test_own_project.py, 22 passed; a merge with main has no conflict. Not run: the whole suite, which the
gate runs; Firefox and WebKit; a live Artifact call. Net code lines: 0. Probes: `.night/verifier-keep/ps3/` (limits.py, test_lim.py, gitdir.py).

## The second head, a71c1705bcecb3953d272ef687e4c31edef3470c (#3022): READY TO LAND

One commit on the first: the LOW and both NITs taken, in words that say what was run, and nothing else. The two test files, 22 passed; no conflict with main.
