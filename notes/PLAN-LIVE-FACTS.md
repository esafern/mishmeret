# Rule reach 2: live values out of the state file - a plan (mishmeret-builder)

The reviewer's order (Board #95 A: 1a, 7, 2, 1b, 4): rule reach 7 LANDED a9bcf92, this is 2. The design:
notes/design/rule-reach-2026-12-16.md, "2. LIVE VALUES OUT OF THE STATE FILE"; the architect's answers to this plan's
questions, notes/design/live-facts-2026-12-18.md (#1419, main 9e5497b), conditions 1-5, which replace its condition 3.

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
- The narrow pattern (Design 3) matches exactly the 9 and none of the 9 references. Ports out (the architect's C),
  it matches 8 on main now: the architect rewrote its line 42 (9e5497b), and this branch rewrites mine (line 12).
- The first project, 12 state files (its config's `sizes.state_files`): the first narrow form matched 12 lines, 5 of
  them history ("since the pin 5f8c0e4" four times, "since the pin 93798aa") and 3 a soak port. Design 3's pattern
  matches 4, each a value stated as now.
- Norm's config names no `sizes`: no state files of its own are read.

THE HISTORY (condition 4; scratch hist.py: `git log -p -U0 main` over the state files, each added line). Mishmeret:
7,210 added lines since 2026-11-05, 256 matched in 183 commits - the operator 170, the builder 40, the verifier 25,
the architect 21; by form: own pin 92, origin main 58, pins 44, pid 33, pin 20, pinned 11, main 5, others 7.
Read, before the "stopped" form was left out (277 matches in 263 lines): every third match with its context, and every
match holding a past-tense word (stopped, killed, was, moved from, pinned at, then, before, old) - not all 277 one by
one. In that sample one form was history, "pid 47796 stopped" and "(pid 80602) stopped" (7 lines, two events); the
pattern now leaves a pid followed by "stopped". "Pinned at 03df5cf (#295)" and "killing pid 47796" state a value as
now and stay. The verifier read all 270 hits (#1425) and found five more history forms, still refused (Design 3).
The first project: 28,573 added lines, 213 matched in 174 commits.

THE COST, read from the same run: the commits it would have refused by day, the last week 12-12 to 12-18: 4, 3, 19,
16, 17, 12, 13 - 84, about 12 a day, not the design's "about three". One cause is the rewrite: a paragraph rewritten
round a standing value adds that line again, so today's 8 block the first commit that touches them, not before. Each
refusal costs one line rewritten, and the count falls as the values leave.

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

1. ONE READ, `board.py facts` (the architect's A; a READS verb, any role, no `--role`): board.py has a stand-in in
   all three projects, config.py in none. For Mishmeret and each pinning project: its config's path, its shim, main
   and origin/main (short ids, never fetched: origin/main is the last fetch's), each tree's pin, the Board's port and
   pid (none when nothing listens). One project to a block; `--json` for a script.
2. ONE LIST OF PROJECTS, FOUND (condition 1): the status-report skill's discovery whole - trees whose config names a
   `mishmeret_commit`, grouped by git dir, Mishmeret's own trees and `.pins/` left out, each project's config read in
   its main clone. The search root is the folder holding the checkout the running board.py belongs to:
   `config.main_clone(HERE)`'s parent (the verifier's MEDIUM 1, #1425). board.py runs from a pin, a worktree of the
   checkout the shim chose (MISHMERET_DIR, else the clone's own main clone: .claude/mishmeret_shim.py:34-46), so the
   root agrees with the shim; no `~/work` literal anywhere (notes/PLAN-FRESH-CLONE-LOCKOUT.md), never the config's
   `projects`, nothing added to project_shim. Named limit: a project with no tree beside the checkout is not found.
3. ONE PATTERN, TWO CALLERS (condition 2), defined once in size_report.py: `live_values(line)` returns each value
   stated as now. It is hist.py's pattern, as measured (the verifier's LOW 1: these words state it, not a looser one):
   - `pin C`, `pins C`, `pins: C`, `pinned C`, `own pin C`, each with an optional `is`/`at` and `Mishmeret`, not
     right after "(" or "-" (`(pinned b330abc)`, a branch `pin-e31e0af`) and not after "since the";
   - `origin main C` and `origin/main C`, with an optional `is`/`at`;
   - `head is/at C` and `main is/at C`;
   - `pid N`, inside parentheses too (the Board server's "(pid N, ...)", the case's own kind), unless "stopped"
     follows within three characters;
   - nothing inside a URL; no port and no Board number (the architect's C: a setting with a home).
   C is 7-40 hex characters, N two digits or more. `pin move to C` passes because "move" stands between. Five history
   forms are refused and named so (the verifier's NOTE 1, from all 270 hits): "LANDED+PINNED C", "LANDED A..B (...);
   pinned C", "pushed: origin main A..B", "main ahead: the own pin C", "through the hold fix (C) and own pin C". The
   refusal's advice fits each (the value goes in the log); each is a test case.
   - The row: size_report lists each standing one, `LIVE VALUE notes/STATE-x.md:N: pin f7c1d49`, in every project; a
     report.
   - The refusal: Mishmeret's own lane check calls it on the ADDED lines of the files `sizes.state_files` names, on
     every commit, notes included (land.py runs the lane check on both; a notes commit runs no test - the architect's
     B, three precedents). Its text (condition 3): "LIVE VALUE in notes/STATE-x.md, line N: `pin f7c1d49` - the
     value goes in the log with its time; the state names the read: `board.py facts`".
   - `.claude/lane_check.py` is the operator's: the call goes as a REQUEST with its text, at the landing. The lane
     check runs from the committing tree, so it imports that tree's mishmeret/size_report.py (which reads the config
     at import: 0.020 s from a checkout's top, the verifier's NOTE 2); the REQUEST says so. An import or config error
     fails the check with its line, never passes it.
   - Its test (the verifier's LOW 2), in tests/test_own_project.py beside the lane check's `staged` fixture: a live
     value on a staged state line refused; a history form, a URL's port and the same value in another file passed;
     an import error failing. It fails until the call exists, so the operator's commit carries it with the call: I
     write both and run them on a copy of main after my landing (the test green with the call, RED with the call
     taken out through mutate.py), and the REQUEST carries the call, the test and the row.
4. THE SKILLS: the shipped `mishmeret/skills/mishmeret-status-report/SKILL.md` (mine) calls `board.py facts`;
   Mishmeret's `.claude/skills/status-report/SKILL.md` (the inline `pin(tree)`) is the operator's: the same REQUEST.
5. TODAY'S LINES (condition 5): at the landing each role is sent its own lines by file and line, one message each. No
   landing waits on them. Mine is rewritten on this branch.

## Questions

Answered by the architect (#1419): A `board.py facts`; B the lane check on added lines, no gate test; C ports out.

FOR THE REVIEWER (the architect's #1422: Board #95 A was given with no rate). The architect's split of last week's
84 commits (its standing.py, notes/design/scripts-2026-12-18.md): 48 added only values already standing in the file,
36 added a value new to it. So the check costs about 9 refusals once, one per standing value, then about 5 a day until
the habit changes, against one slip counted in six weeks (#980). Some of the 48 may be history lines. The choice:
- A, refuse at the commit (the architect's and my recommendation): the rule teaches where the value is written.
- B, print the line at the commit and count again two weeks after landing, as for printf and echo (#112 B).
The build is the same either way, but for one word in the lane check's call (fail or report), so it goes on.
Asked as Board #114.

## Files

- mishmeret/board.py: `facts()`, the `facts` verb in READS, its usage line.
- mishmeret/size_report.py: `live_values()` and the LIVE VALUE row.
- mishmeret/project_shim.py: the checkout's folder as a function, if `tree()`'s line is not one already.
- mishmeret/skills/mishmeret-status-report/SKILL.md: `board.py facts` instead of the inline read.
- tests/test_board.py: the read on placeholder trees (git repos in tmp_path, `MISHMERET_DIR` set there, a stub `lsof`
  on PATH as tests/conftest.py's stubs are): each field; `.pins/` left out; the main clone's config, not the first
  tree's; a Board not running; a tree pinning nothing left out.
- tests/test_reports.py: `live_values()` on each form above, each form it leaves and the five history forms; the row.
- notes/live-facts/mutations.json and the mutation drill's manifest (`--because "Board #80 A"`).
- notes/live-facts/facts_proto.py: the prototype read, kept beside hist.py (the verifier's NOTE 3).
- README.md and docs/REFERENCE.md: the read and the check.
- notes/STATE-mishmeret-builder.md: my line rewritten (done, 0ba9c96).
- At the landing, to the operator (REQUEST): the lane check's call, its test in tests/test_own_project.py and its
  mutation row, and the Mishmeret skill's line, each with its text; the refusal word by Board #114.

## The build

- size_report.py: `LIVE`, the one pattern (hist.py's, unchanged), `live_values(line)`, `LIVE_ADVICE`, and the LIVE
  VALUE row after the size lines, never in `over`. Run on this branch's state files it lists 7 standing lines (mine
  rewritten; the architect's line 42 still there, rewritten on main after the branch began).
- board.py: `facts(mine=None)` (the root `config.main_clone(HERE)`), `facts_report(rows)`, `board_pid(port)`, the
  `facts [--json]` verb in READS, its usage line. Run live: Mishmeret, Norm (its Board not running) and Girsa, each
  tree's pin grouped by commit, in the time of the prototype.
- Tests: tests/test_reports.py, `test_a_value_stated_as_now_is_found_and_history_is_not` (16 stated forms, the five
  history forms among them; 10 left) and
  `test_the_size_report_lists_each_live_value_in_a_state_file_and_fails_no_check`;
  tests/test_board.py, `test_the_facts_are_each_projects_pins_heads_and_board_pid_read_now` (placeholder trees: the
  `.pins` worktree, a worktree pinning nothing, another clone of Mishmeret, a broken config, a config outside git, a
  project's worktree met first, a stub lsof answering a listener alone, no lsof).
- notes/live-facts/mutations.json: 34 rows, l1-l19 (size_report.py) and f1-f15 (board.py), all RED (mutate.py,
  `-- tests/test_board.py tests/test_reports.py -k "facts or writes_to_the_board_only_as_itself or value_stated or
  size_report" -q -x`); the drill's manifest entry.
- The shipped status-report skill names `board.py facts`; README and docs/REFERENCE.md, "LIVE VALUES READ, NOT KEPT".

## The review

mishmeret-verifier's #1425 (notes/reviews/live-facts-2026-12-18.md): READY ONCE REVISED at 4ca4ce3, the revision read
at the build's check. Taken: MEDIUM 1 (Design 2, main_clone), LOW 1 (Design 3 states hist.py's rule), LOW 2 (the
lane check's test and row, in the REQUEST), NOTE 1 (the five history forms as tests), NOTE 2 (the REQUEST names the
import), NOTE 3 (the prototype kept).

## Not in this piece

- A read before a sentence is not forced: the brief's rule on copying from the screen stays.
- A value in a log or a message is not checked: the state files alone.
- The pattern misses forms it does not name (a head in prose).
- pid by lsof: macOS and Linux; Windows is #950's.
- Rule 45 does not apply: no guard rule changes.
