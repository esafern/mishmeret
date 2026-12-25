# M97: a landing's frozen copy marked just-read (#2337): the build, checked at b69b90fd (2026-12-24)

builder-land-dates at b69b90fd3bed25996798626da1164074058e7b21, one commit on main 7e2fd418. plan+build together
(7 lines): notes/PLAN-LAND-DATES.md. A fault met, not given a turn by the reviewer: a code landing's frozen gate
running across 03:35 went falsely red (the operator's #2337), because macOS's dirhelper swept the copy's .git/HEAD
(mtime/atime of Nov 1, kept by cp -c -R) mid-gate.

Verdict: **READY TO LAND** (#2339), no finding.

## The premise, confirmed (not just inferred)
The fix only helps if the cleaner spares a recently-READ file (atime), since `_just_read` updates atime and keeps
mtime. I confirmed this beyond the plan's inference:
- `cp -c -R` keeps the original's OLD atime on the copy: a file dated 2025-11-01, copied, had the copy's atime still
  2025-11-01 (my probe). So the copy's files carry an old atime - the bug.
- 21 files in this machine's TMPDIR now have mtime over 3 days old but atime under a day, and survived this morning's
  03:35 (my `find -atime -1 -mtime +3`): the cleaner spares a recent atime. With the builder's 17,273 survivors
  (written >3d ago, read since), the premise holds.
- Even if the premise were wrong (cleaner by mtime), `_just_read` keeps mtime, so the fix is a harmless no-op, never a
  regression. Safe to land now; the builder's four placeholder files (mh-dates-placeholder) at the next 03:35 are the
  last word that it WORKS. I could not read the dirhelper binary's criterion directly; the survivor counts are the
  read from the live system.

## The fix
`_just_read(tree)`: walks the copy, `os.utime(p, ns=(now, st_mtime_ns), follow_symlinks=False)` - atime now, mtime
kept, link targets untouched - called in `_frozen_gate` right after the copy. The `names`/`tip` clones are git's (new
files). 2.6 s on 95,068 files. Self-contained; no part owed to another role (R64).

## What I ran, on a clone at b69b90fd
- tests/test_guard.py -k "frozen_copys or the_gate_after_a_landing": 3 passed. The new test ages .git/HEAD and a kept
  file, runs _frozen_gate, and asserts each copy file has a recent atime and the old mtime, and the outside link
  target is untouched.
- notes/land-dates/mutations.json, 3 rows, each RED at its own line, baseline first: d1 (the `_just_read` call), d2
  (mtime kept, not now), d3 (follow_symlinks=False, the link not followed out).
- No reader of a file's access time in the repo (git grep st_atime/atime over product and tests): nothing a gate runs
  depends on it. Girsa's tree not grepped (its verifier's, R62); low risk - the copy's atime, set to now, thrown away.

Not run: the whole suite (the landing's gate runs it; the builder ran it, 608).

## The last word, 2026-12-25 (the builder's #2534)

At 03:35 the cleaner took one of the builder's four placeholder files, the one neither read nor written of late. It left
the one written on 11-14 and read on 12-24, as `_just_read` needs. The builder's reading, not seen by me: the files are
removed. My own look, cut off at 20 s and two levels deep: three files written over three days ago are left, all three
read since. Not run by either: a landing standing across 03:35 with the fix.
