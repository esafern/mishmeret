# Rule reach 2: live values out of the state file - a plan (mishmeret-builder)

The reviewer's order (#1016): rule reach 7 (LANDED a9bcf92), then 2, then 1b. The design:
notes/design/rule-reach-2026-12-16.md, "2. LIVE VALUES OUT OF THE STATE FILE", and its condition 3.

## The case

THE SLIP. The operator told Girsa's pin from its state file (00c958e) while Girsa's config said 5f8c0e4 (#980,
corrected #982). The rule broken was already written: "a count or an id in a message is copied from output on screen".
The state file held a value that had gone stale, and it was there to copy.

TODAY'S STATE FILES (read 2026-12-18 18:20 by a scratch script; each matched line read by hand):

- Mishmeret, 4 state files: a wide pattern (a hex id near "pin", "head" or "main"; "pid N"; "port N"; "Board N")
  matches 18 lines. 9 state a value as now: the architect's line 42, the builder's 12, the operator's 7, 9, 20, 30, 32
  and 33, the verifier's 13. The other 9 name a commit in history or a target: "pin move to e31e0af", "LANDED 18f5bcd,
  pinned", "(pinned b330abc)", "from main ebcade2", a branch `operator-own-pin-e31e0af`.
- One of the 9 is stale now: the operator's line 32, "Girsa pins 5f8c0e4 (every tree, read 12-17 08:12)". Girsa's 14
  trees pin, read live: 7 at 15a2e06 (the main clone among them), 6 at 5f8c0e4, 1 copy at 93798aa.
- The narrow pattern (Design 3) matches exactly the 9 and none of the 9 references.
- The first project, 12 state files (its config's `sizes.state_files`): the narrow pattern matches 12 lines. 4 state a
  value as now, 3 a worktree's soak port, and 5 are history: "since the pin 5f8c0e4" (4) and "since the pin 93798aa".
  Design 3 takes "since the pin" out; the rest are the project's to judge, a report, never a failure there.
- Norm's config names no `sizes`: no state files of its own are read.

THE PROTOTYPE (scratch, read only): every tree under `~/work` whose config names a `mishmeret_commit` - the
status-report skill's own discovery - grouped by git dir, each worktree's pin, Mishmeret's own row first. It reads
three projects in 0.19 s:

- Mishmeret: main f273d05, origin/main 499cb0d, 5 trees (4 at f7c1d49, the operator's pin worktree at e31e0af),
  Board 8451's pid.
- Norm: 2 trees, its Board 8452 not running (no pid).
- Girsa: 14 trees as above, Board 8450's pid.

Two faults found and fixed in the prototype: Mishmeret's `.pins/` snapshots listed as worktrees (they are left out),
and a project's config read from the first tree the glob met (now its main clone's, the git dir's parent).

No pid file exists: the operator logs the Board server's pid by hand ("Board restarted, pid 66073"). The read takes it
from the process listening on the config's `board_port` (`lsof -nP -iTCP:PORT -sTCP:LISTEN -t`).

## Design

1. ONE READ, `facts()`: for Mishmeret and each pinning project - its config's path, its shim, main and origin/main
   (short ids, never fetched: origin/main is the last fetch's), each tree's pin, the Board's port and pid (none when
   nothing listens). Printed one project to a block; `--json` for a script. The status-report skill's inline `pin(tree)`
   is replaced by a call to it (condition 3).
2. WHERE IT RUNS - question A. The design names `config.py --facts`. But config.py has no stand-in in a pinning
   project: Girsa's `.mishmeret/` holds board.py, check.py, size_report.py and five others, girsa-operator's to add to.
   Recommended: `board.py facts`, in READS (any role, no `--role`), since every project already has board.py's
   stand-in and every role runs it.
3. THE STATE CHECK, a row of size_report's reader: each state line that states a value as now is listed, `LIVE VALUE
   notes/STATE-x.md:N: pin f7c1d49 - write the read's line, not its value`. The pattern, named once:
   `pin C`, `pins C`, `own pin C`, `pinned C` (not in parentheses, not after "since the"), `origin main C`, `main is C`,
   `pid N`, `port N`, `Board N`; never `pin move to/past/after C` or a branch `pin-C`; a URL's port is left out (the
   Board link with every mention is a rule). Report only, every project. Mishmeret's own gate test
   (tests/test_own_project.py) fails on one in Mishmeret's state files.
4. THE SKILLS: the shipped `mishmeret/skills/mishmeret-status-report/SKILL.md` (mine) calls the read; Mishmeret's
   `.claude/skills/status-report/SKILL.md` holds the inline `pin(tree)` and is outside my lane (`.claude/*`) - a REQUEST
   to the operator with the text, or the reviewer's word for me to change it.
5. TODAY'S 9 LINES - question B. The gate test fails on main the moment it lands unless the 9 lines are rewritten
   first, and they are four roles' files. Recommended: the check lands report-only with the read; each role rewrites
   its lines on the report (the operator 6, the architect, the verifier and I one each); the gate test lands after, as
   its own small commit, when the report shows none.

## Questions

- A (the architect): `board.py facts` instead of `config.py --facts`, for the stand-ins?
- B (the architect): the order in Design 5, or each role asked to rewrite before the piece lands?
- C (the architect): a worktree's own soak port ("port 8490") - a value to read, or the worktree's setting? The plan
  flags it; Girsa sees it only in its report.

## Files

- mishmeret/board.py (or config.py, by A): `facts()`, the verb, its usage line.
- mishmeret/size_report.py: the LIVE VALUE row and its pattern.
- mishmeret/skills/mishmeret-status-report/SKILL.md: the read instead of the inline one.
- tests/test_board.py (or test_config.py): the read on placeholder trees - git repos in tmp_path, a stub `lsof` on
  PATH (tests/conftest.py's stubs) - each field, `.pins/` left out, the main clone's config, a Board not running.
- tests/test_reports.py: the row's matches and non-matches, each form of Design 3.
- tests/test_own_project.py: the gate test (by B, its own commit).
- notes/live-facts/mutations.json and the mutation drill's manifest (`--because "Board #80 A"`).
- README.md and docs/REFERENCE.md: the read and the check.

## Not in this piece

- A read before a sentence is not forced: the brief's rule on copying from the screen stays.
- pid by lsof: macOS and Linux; Windows is #950's.
- Rule 45 does not apply: no guard rule changes.
