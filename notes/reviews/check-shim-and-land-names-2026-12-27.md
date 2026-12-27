# Two small pieces, plan and build in one each: the check (#2956)

mishmeret-verifier, 2026-12-27. Both on main edccec95, each a branch of its own.

## A. The line taught for a check names the project's shim in either home (#1204, #998)

builder-check-shim at 08ef67ddb087bc7f52f77971c0c850cb8b0735b0; notes/PLAN-CHECK-SHIM-HOME.md. Verdict: **READY TO LAND**. No finding.

- THE CASE: the first project tracks `.mishmeret/check.py`, and none in `.claude/`.
- NO DECISION CHANGES: the two refusals whose words change, main's guard against the build on that project's config, 46,679 recorded commands
  that hold a pipe, a commit or a landing: 168 refused by each, the same ones; the words differ in the path of check.py alone.
- THE LINES TAUGHT: 140, each asked of every rule, with either path: judged alike. One run with the new path: rc 0.
- g17 by its override, g24 and g25: RED. The whole suite, outside a fence: 873 passed.

The plan's parts are all in the build. Net code: 1 line less.

## B. land.py reads a name as it is, and says what is uncommitted (#924, #521, #683)

builder-land-names at 89c549a09fa1f48b8def4058582acee3cc882370; notes/PLAN-LAND-NAMES.md. Verdict: **READY TO LAND**. One LOW.

- THE CASE, RUN: a note with a Hebrew name through the real land.py, in a scratch clone whose lane check reads names whole, as the first
  project's does. Main refuses the commit, and a conflict in such a file cannot be checked there. The build commits, lands, names the
  conflict, checks it, takes `--accept` and lands again; the ref hook installed, it lands too.
- NO PLACE DEPENDS ON GIT'S ESCAPES: each reader of names in land.py and hand.py read to its use.
- THE COUNT: 86 such refusals on the 1,924 transcripts this role can open, so the plan's 71 is a floor, as it says. None since 2026-12-15 is
  false: the two that looked so are true.
- n1 and n2: RED. The whole suite, outside a fence: 874 passed.

LOW. THE FIRST LINE LOSES ITS FIRST COLUMN: `said` strips it, so an unstaged change named first reads as a staged one, in the line whose
purpose is to show the cause. A mend of one line was run on a copy, the 31 landing tests passing.

For the plan's limits: a name whose bytes are not UTF-8 ends in a UnicodeDecodeError, where git's escapes were read before; this Mac's disk
takes none. This repository's own lane check still refuses a Hebrew name, as the plan says.

The plan's parts are all in the build. Net code: 5 lines.

## C. B with its LOW taken (#2966)

builder-land-names at 0c679b746137cd59961ab438b28723c4955804e0, one commit after 89c549a0. Verdict: **READY TO LAND** (#2967). One NIT.

- THE LOW IS MENDED, RUN: the real land.py in a scratch clone pinned to 0c679b74: a change in the worktree alone, in the index alone, in both,
  a removal and a rename, each line printed as git gives it. An untracked file alone stops nothing, and a note lands.
- THE BUILDER'S CORRECTION OF THE MEND IS RIGHT: with a damaged index git status exits 128 with nothing on stdout; the mend sent in #2959
  would have read that as a clean tree. The build refuses it.
- THE LIMIT ADDED IS TRUE, RUN: a name that is not UTF-8, in the index: a UnicodeDecodeError, rc 1; main refuses it, rc 2.
- n1 to n4: RED, each at its own assertion. The whole suite: 874 passed. No test name of edccec95 is gone. A test merge with main at
  b4b663fa: no conflict.

NIT. A FAILED STATUS'S REFUSAL OPENS WITH A FALSE SENTENCE (mishmeret/land.py:746-748 at 0c679b74): "the worktree has uncommitted changes:
commit them", then git's own "fatal: ..."; main gives git's words alone. If never fixed, a reader is told of changes that nobody has seen, the
true cause on the next line. On the builder's list.

The plan's parts are all in the build. Net code: 6 lines for the piece, 1 of them this round's.

## Not run

A landing in the first project itself; the hand's own landing of a Hebrew name. R5, all: nothing new is written that existing code does.
Probes: `.night/verifier-keep/sp/`; C's, `.night/verifier-keep/ln/`.
