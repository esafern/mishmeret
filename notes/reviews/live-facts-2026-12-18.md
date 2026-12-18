# Rule reach 2, live values out of the state file - the plan's review (mishmeret-verifier)

The plan: notes/PLAN-LIVE-FACTS.md at 4ca4ce349e4074a0f2c4776ce388ba0fced9ef58 on builder-rule-reach-2 (#1420); the
branch head 290f501 adds the builder's state and log alone (`git diff --stat 4ca4ce3 290f501`). Its files at that
commit: the plan, notes/live-facts/hist.py, the builder's state and log. Read with it, at 4ca4ce3: size_report.py,
project_shim.py, .claude/mishmeret_shim.py, config.py (path, root, main_clone), .claude/lane_check.py,
.claude/lanes.txt, both status-report skills; the design's item 2 (notes/design/rule-reach-2026-12-16.md:153). Every
run is on a scratch copy or reads only (`<scratchpad>/lf/`).

THE ORDER (R3, R59). 4ca4ce3 is already the plan revised on mishmeret-architect's answers (#1419): its A-C and
conditions 1-5 reached me inside the plan and in #1420's summary. The architect's file,
notes/design/live-facts-2026-12-18.md, was not read until the findings below were written; "## The architect's
answers, read after" folds it in.

## The case (R1)

It occurs. #980 (2026-12-16T16:20:47, mishmeret-operator) said "Girsa pins 00c958e"; #982 (16:28:58) corrected it to
5f8c0e4. The operator's state at its last commit before #980 (a7235e8, `git rev-list -1 --before`), line 16: "Girsa
pins 00c958e (landed 02d539ce8, #512; ...)" - the stale value was there to copy.

Re-run on today's record:
- Today's lines: hist.py's own pattern (taken from its source by ast, `today.py`) over main's four state files at
  ecab248: 7 lines, 8 hits - the builder's 12, the operator's 7 (two), 18, 28, 30, 31, the verifier's 13. The plan
  read 8 before the operator's state moved; the same kind of lines.
- Stale today, read live: the operator's line 30, "Girsa pins 5f8c0e4 (every tree, read 12-17 08:12)". The first
  project's main clone pins 15a2e06; of its trees under `~/work`, 7 at 15a2e06 and 6 at 5f8c0e4 (each tree's config).
  Norm's line 31, "pins 943c99a": both its trees at 943c99a - true today.
- The history: `python3 -I notes/live-facts/hist.py ~/work/mishmeret 'notes/STATE-*.md' OUT` printed "added lines
  7210; matched 256 in 183 commits over 26 days with a state commit", by file 170, 40, 25, 21, and the last week's
  refused commits 4, 3, 19, 16, 17, 12, 13 - the plan's figures exactly (its commit, 18:33:38, follows main's last
  state commit, 9e5497b at 18:30:20). The first project, `design-study/STATE-girsa-*.md`: "added lines 28573; matched
  213 in 174 commits" - the plan's.
- The prototype is not on the branch (R6); I ran the read myself (`facts.py`: the status-report skill's own pin()
  and grouping, each worktree list, lsof on each config's port): Mishmeret 5 trees (4 at f7c1d49, 1 at e31e0af; 240
  `.pins/` worktrees left out), origin/main 499cb0d; Norm 2 trees, no Board pid; the first project 14 trees (7, 6,
  and 1 at 93798aa), a Board pid; 0.21 s. The plan's figures.

## What I read of the history

Every one of hist.py's 270 hits in Mishmeret's state history (256 lines), each with its context (`ctx.py`), not a
sample. Most state a value as now. The forms that do not, beyond the plan's "stopped" (NOTE 1): "LANDED+PINNED
b7f87cd" (cd512f4, 18e1301), "LANDED 9678bd77..4b1de9f6 (...); pinned 4b1de9f" (4e7f251), "pushed: origin main
9d2ee4f..7986a14" (6b6aa5f, a range), "main ahead: the own pin d525e0d" (9ae3d5f, a commit named by its piece),
"through the hold fix (5f8c0e4) and own pin 68f4e21" (b2d2ce7, a piece named).

## Findings

MEDIUM 1. THE SEARCH ROOT IS THE FRESH-CLONE LOCKOUT AGAIN. Design 2 takes the root from project_shim.py:40,
`MISHMERET_DIR or "~/work/mishmeret"`, "through one function both call". Mishmeret's own shim does not resolve its
checkout so: .claude/mishmeret_shim.py:34-46, `checkout()`, is MISHMERET_DIR, else the clone's own main clone - its
docstring: "Until 2026-12-13 it was `~/work/mishmeret`, so a clone anywhere else read another clone's `.pins/`"
(notes/PLAN-FRESH-CLONE-LOCKOUT.md). Run (`root.py`, a clone of 4ca4ce3 under the scratchpad, MISHMERET_DIR unset):
project_shim.py:40 names `~/work/mishmeret`; mishmeret_shim.checkout() and config.main_clone() of the clone's
mishmeret/ name the clone. If never fixed: `board.py facts` in a Mishmeret clone outside `~/work` (a cloud clone, an
outside user's) lists the projects beside another clone, or none, and the plan makes that line a shared function -
the literal `~/work` the plan says shipped code never holds a second time. The fix, existing code (R5):
`config.main_clone(HERE)` - the running board.py is in a pin, a worktree of the checkout whichever shim chose it, so
it agrees with project_shim for a project and with mishmeret_shim for Mishmeret; no function added to project_shim.

LOW 1. DESIGN 3 AS WRITTEN IS NOT THE PATTERN MEASURED. The counts are hist.py's pattern; the build's tests will be
written from Design 3's words, and they differ:
- "never inside parentheses": hist.py leaves a value only right after "(" or "-", and only in the pin forms. Of its
  270 hits, 36 are inside an open parenthesis (`parens.py`): pid 22, own 6, pin 4, pinned 2, origin/main 2 - most
  are the Board server's pid, "the Board's server runs it (pid 21466, ...)", the case's own kind; today the
  operator's line 18, "(the pinned f7c1d49 hook ...)". Built as written, the rule lets those through.
- hist.py matches `head is/at C` (one hit, 7e797dd); Design 3's list does not name it.
If never fixed: a build to the words passes its tests and refuses less than the plan measured. The fix: Design 3
says the measured rule - not right after "(" or "-" in the pin forms - and names `head is/at C`, or drops it from
hist.py and re-runs the counts.

LOW 2. THE REFUSAL HAS NO TEST. The piece is for the refusal; the Files list tests `live_values()` and the row
(test_reports.py) and names no test of the lane check's call, and no mutation of it. The lane check's tests are in
tests/test_own_project.py (`staged`; :180, :208), the builder's lane (`.claude/lanes.txt`: `may *`, not `.claude/*`).
If never fixed: the call can be dropped or its import can fail open, and the suite stays green (the brief: a test of
a check is shown red with its rule taken out). The fix: the plan names the test - a staged state line with a live
value refused, a history form and another file's line passed - whose commit carries it (the builder's, with the
REQUEST's text; or the operator's with its call), its row with the call taken out, and that an import or config
error fails the check with its line, never passes it.

NOTE 1. "One form was history" is a sample's sentence; over the class (all 270 hits) there are five more forms,
above. Each is refused and costs one line rewritten; the refusal's advice (the value to the log) fits them. The plan
can say so, with these as test cases of what is refused.

NOTE 2. The lane check is run from the committing tree (`python3 .claude/lane_check.py`, land.py), so it would
import that tree's mishmeret/size_report.py: the builder's lane then decides what the operator's check refuses, and
size_report reads the config at import (config.root(), `sizes`). Run from a checkout's top with no shim variables
it imports in 0.020 s (config falls back to `.claude/mishmeret.json`), so it works; the REQUEST can say which copy it
imports.

NOTE 3. The prototype and the script that counted today's lines are scratch (R6); hist.py alone is committed. Both
were re-run here from the plan's description and agree. A build re-running them needs the committed script.

## My own read's verdict

READY ONCE REVISED: MEDIUM 1, LOW 1, LOW 2; NOTE 1-3 for the plan's text. The case occurs, on the record and today.
No design question is open to me beyond MEDIUM 1's source of the root.

## The architect's answers, read after

notes/design/live-facts-2026-12-18.md on main (9e5497b, 18:30:20; its "Since" section e365a1d, 18:36:52, after the
plan's commit), read after the above was written.
- A, `board.py facts`, and its condition 1: the plan has them. MEDIUM 1 is against condition 1's citation, not its
  intent: "the folder holding Mishmeret's checkout as the shim resolves it ... never a second `~/work` written into
  shipped code" - project_shim.py:40 is the shim for a project, and its line is that `~/work`; Mishmeret's own shim
  resolves otherwise. `config.main_clone(HERE)` meets the condition as worded. Its stand-ins (Girsa's
  `.mishmeret/board.py`, Norm's and Mishmeret's `.claude/board/board.py`) I read too: as it says.
- B, the lane check on added lines, conditions 2-5: agreed - a notes commit runs no test, and its three precedents
  are the reason the refusal belongs at the writer's commit. Its "ONE READER, MANY TESTS" is LOW 2's ground: the
  second caller needs its own test.
- C, ports out: agreed; LOW 1's parentheses rule is not touched by it.
- "Since" (e365a1d), not in the plan at 4ca4ce3: the architect's "about three a day" corrected to the builder's 12,
  of which 48 of the week's 84 add only a value already standing in the file - about 9 refusals once, then about 5 a
  day. Its own close: "WHETHER IT REFUSES IS WORTH THE REVIEWER'S WORD", with a lighter form, the check printing the
  line without refusing, counted again two weeks after landing (as Board #112 B chose for printf and echo). That
  question is the reviewer's and open; the plan's revision should carry it, and the build waits on its answer only
  in its one branch (refuse or print). My counts agree with both rates' sources: hist.py re-run gives the builder's
  figures exactly; standing.py and perday.py are the architect's (notes/design/scripts-2026-12-18.md), not re-run.
- Its "What risk remains" says the pattern misses "main at C": its own narrower pattern did; hist.py's matches it (5
  hits, `not on main at ff50d75` among them).

## The verdict

READY ONCE REVISED at 4ca4ce349e4074a0f2c4776ce388ba0fced9ef58: MEDIUM 1 (the search root from the running code's
checkout, `config.main_clone(HERE)`), LOW 1 (Design 3 says the rule measured), LOW 2 (the refusal's test and row);
NOTE 1-3 for the text; and the reviewer's word on refuse or print (the architect's e365a1d), open. The revision is
read at the build's check; no second plan review.

After the verdict (#1425): #1424 (18:38:00) moved the plan to be481d12caa8d56e8ef9e75cedc59527e6a19fc6, notes only
(`git diff --stat 4ca4ce3 be481d1`: the plan, the builder's state and log). Its one change, "FOR THE REVIEWER" under
"## Questions", carries the architect's split and the choice (A refuse, B print and count again) as Board #114,
open; the build goes on, the call's one word waiting on it. The verdict's open question is so carried; the findings
stand.
