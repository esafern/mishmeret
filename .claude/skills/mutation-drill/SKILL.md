---
name: mutation-drill
description: Run every stored mutation again on one head of Mishmeret's main - each row through mishmeret-mutations' mutate.py on a frozen copy, each GREEN checked on the whole suite and a clone, the dated result compared with the last - and report what changed; the monthly drill (notes/PLAN-MUTATION-DRILL.md), for the role that runs it (Board #81).
---

The reviewer, Board #80 A: the monthly mutation drill lives here. Its plan is notes/PLAN-MUTATION-DRILL.md; its design
and conditions, notes/design/mutation-drill-2026-12-15.md.

**Why:** each landed piece stored rows that take one of its rules out - each RED when it landed, its test seeing the
rule. Nothing ran them again: a test changed later can stop seeing its rule, and only a row run again shows it. A
row GREEN now is that finding.

**The steps:**
1. THE CPU, before anything: the operator's rule (`top`'s idle, never the load) - a whole run is hours at 2 workers.
2. A FROZEN COPY of main's head that no one edits: `git clone -s ~/work/mishmeret <scratch>/frozen`. `<scratch>` is a
   folder that a reboot leaves, outside every repository: `~/Library/Caches/mishmeret-drill/<date>`. What a stopped run
   goes on from is in it, and a copy inside a worktree would be, to git, that worktree. Nothing clears it, and a run
   leaves some 1.3 GB there: delete it once the record is on main.
3. THE BASELINES first: `<the config's python> -I <scratch>/frozen/.claude/skills/mutation-drill/drill.py
   <scratch>/frozen <runs> <scratch>/drill --baselines`. Every selection, the whole suite and the clone's tests must
   pass unmutated; a red one is fixed (or its tests named) before the run. The run in the same scratch has them, and
   makes none that passed again.
4. THE RUN: the same without `--baselines`, through the machine's slots: `python3 .claude/slots.py run --take 2 --wait
   600 -- <the line of step 3> --workers 2`, the baselines too. It holds two of the four for its whole length, so one
   that `--hold` would keep waiting for hours is stopped instead (below): it goes on from where it was. Its output to a
   file, its status read. It may be stopped at any time, and the same command goes on where it was, by what it kept in the scratch
   (`kept.jsonl`, gone once the record is written). `--hold '<command>'` makes it wait by itself: no pytest run begins
   while the command fails, and what the command prints is said. THE CLEAN STOP: make that command fail, wait until
   `pgrep -P <the drill's pid>` lists nothing but the command's own runs, then stop the drill by that pid, which
   `slots.py who` names, once `ps -p <pid>` shows drill.py: a role in a fence can write any pid there. Stopping
   `slots.py` leaves the drill running. One killed in the middle of a row leaves that row's pytest, which a mutation
   can make loop for ever.
   `<runs>` is `notes/reviews/mutation-drill/` in the verifier's worktree: the run writes its record there,
   `<date>-<main's short sha>.md`, every row in it, and compares it with the newest earlier one there. Commit the
   record (a notes landing takes it) and the review, notes/reviews/mutation-drill-<date>.md: the counts, and each row
   that is not RED. A PART (`--only FILE ...`) takes a `<runs>` of its own in the scratch: its record there would be
   what the next whole run is compared with.
5. READ EACH LINE: a GREEN is a finding - its test no longer sees its rule (once fixed, a row of
   notes/reviews/ESCAPES.md, the verifier's). A row "seen only by the whole suite or a clone" has its selection
   widened in manifest.json before the next run; one that a clone's tests alone can see has the selection `["clone"]`.
   A row not found once is re-pointed or retired in overrides.json
   (`{file: {row: {"old", "new"} or {"retired": why}}}`) with its reason - except a skill's self-check.json row: that
   is a finding to the file's owner, fixed in self-check.json itself, never in overrides.json (its own skill runs it
   at each change, and mutate.py fails on a row not found once). A TIMEOUT or FAULT is read like a GREEN.
   A row's line names its failing test alone; each failure's own words are in `<scratch>/drill/said.txt`, read there
   and never committed - they hold paths and names the lane check refuses (#705, #707).
6. THE REPORT to mishmeret-architect and mishmeret-operator: the counts copied from the output, each GREEN, each
   re-pointed or retired row with its reason.

**The rules:**
- manifest.json names every tracked `notes/*mutations*` file and every skill's `self-check.json` (Board #107 A)
  (tests/test_mutation_drill.py holds it to them): a piece's new mutations file adds its entry, with the selection
  its own run used.
- Never on a tree being edited: the frozen copy only. mutate.py copies it whole less `.git`; the tests that need git
  (drill.py's CLONE) run on a `git clone -s` of it.
- Every count copied from the output, never typed from memory.
