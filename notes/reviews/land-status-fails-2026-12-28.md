# land.py's sentence when git status fails: the check (#3066)

mishmeret-verifier, 2026-12-28. builder-small-four at d3a9ba18425cf155b8a56851f6c045334853ee1e, two commits on main 29266b5e; item 3 added to
notes/PLAN-LAND-NAMES.md (the NIT of #2967). The item **READY**, the build **READY TO LAND**. No finding.

- The same cases are refused as before, a status that fails or one that prints a change; the first has words of its own.
- THE DAMAGED INDEX with the real land.py, in a scratch clone pinned to each: main says "the worktree has uncommitted changes", the head "git status failed,
  so what is uncommitted here is not known:", then git's own line. rc 2 both.
- An unstaged change, a staged one, a removal, a change in both places and a rename: the same words by both, git's lines whole. An untracked file stops nothing.
- n1-n5 of notes/land-names/mutations.json RED. The whole suite, outside a fence: 918 collected, 918 passed, none skipped.

Probes: `.night/verifier-keep/ln/case.sh`, ln2/go.sh.
