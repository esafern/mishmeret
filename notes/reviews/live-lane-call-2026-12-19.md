# Rule reach 2's lane-check call - the check for landing (mishmeret-verifier, 2026-12-19)

The piece: e24fe26d23ad900127bb17d0ed59af5ac2d0c0f2 on operator-live-lane (base main dc55044), the operator's
REQUEST #1479: mishmeret-builder's notes/live-facts/lane-call.patch as refreshed at 66869545 (#1433, #1474, #1475),
applied by the operator. The plan: notes/PLAN-LIVE-FACTS.md, Design 3 ("The refusal", "Its test") and 4-5. The word:
Board #114 A, refuse. Owed to this check since V338 (#1429: "the call and its test come to me as their own piece").

**Verdict: READY TO LAND** at e24fe26, with LOW 1 and NOTE 1-2, none blocking. A docs-only fix of LOW 1 does not come
back.

## What ran

Each on a clone of the main clone in the scratchpad, never the operator's worktree.

- Applied unchanged (R9). The patch file at 66869545, `git apply` onto a clone at dc55044 (`--check` rc 0, apply rc
  0), then `git add -A; git diff --cached --quiet e24fe26`: rc 0. The tree equals e24fe26's. (The patch file reads
  as two patch-ids under `git patch-id`, so the trees are compared instead.)
- The gate, frozen form: `land.py gate --tree <clone at e24fe26>` from this role's worktree: exit 0, 450 passed,
  13 warnings in 315 s.
- The 7 rows, through the drill on a `git clone -s` of e24fe26 (`--only notes/live-facts/lane-mutations.json`):
  baselines "selections 3 ..., red 0"; the run "rows 7: RED 7, GREEN 0, apart 0, EXIT 0, faults 0, timeouts 0".
  Each is red at `test_a_live_value_on_an_added_state_line_is_refused_with_its_line`, on its own assertion
  (said.txt): g2 on "history, and a value in a log, pass", g7 on the traceback the narrowed `except` lets out, the
  rest on the refusal's text or rc.
- The case, run: e24fe26's lane check in the clone, `mishmeret-architect --range a9d661f^..a9d661f`: rc 1, "LIVE
  VALUE in notes/STATE-mishmeret-architect.md, line 41: own pin f7c1d49 - the value goes in the log with its time;
  the state names the read: board.py facts". Line 41 at a9d661f is that line. The words are the plan's (Design 3),
  without its backticks.
- Its reach on the record (R37, R50), ll/reach.sh: e24fe26's lane check on each main commit in 870ea23..dc55044 that
  touches a `notes/STATE-*.md`, as its subject's role: 32 commits, 0 with a LIVE VALUE. The same loop over
  a9d661f^..870ea23: 25 commits, 1 (a9d661f), so the loop sees one. Each open branch's range from its merge-base
  (builder-audit-b, -job-slots, -live-lane, -no-tmux, -session-requests, -tmux-servers, operator-live-lane): none.
- Main's four states, `mishmeret/size_report.py` in the clone: rc 0, no LIVE VALUE line (the operator's #1479 says
  the same; its six lines of #1432 went to its log in e36a1b5).

## Read

- .claude/lane_check.py: the call rides the existing diff loop (`-U0`, so the new side's count `at` moves on `+`
  lines alone, and a "\ No newline" line moves nothing). `--no-renames` makes a renamed state file's lines all
  added, so they are judged too. The import is the committing tree's. All of lane_check.py's own imports run before
  the `sys.path` insert, and mishmeret/ holds no module with a standard library's name. size_report's own `import
  config` needs that folder on the path (.claude/check.py, land.py and mishmeret_shim.py insert theirs the same way).
- tests/test_mutation_drill.py:112 loads lane_check.py into pytest's process and calls `forbidden()` alone, never
  `main()`, so the insert never reaches the suite's path.
- How land.py runs it (the pin e31e0af): mishmeret/land.py:113 runs the committing tree's own `.claude/lane_check.py`
  with that tree as its folder; a landing rebases (:708) before its lane check (:730).

## Findings

- **LOW 1.** docs/REFERENCE.md:388-389 at e24fe26 still reads "Mishmeret's own lane check is to call it on each
  added state line: the operator's file, asked by REQUEST at the landing; refuse or warn is Board #114". This commit
  makes the call, and #114 is answered A. README.md:175 names the size report's row and not the refusal.
  If never fixed: the reference tells a reader that a live value in a state file is only listed, and that the
  question is open. The commit that adds a line is refused, and the page never said it would be. Seen by `git grep -n
  "LIVE VALUE\|live value" e24fe26 -- README.md docs/REFERENCE.md`. A docs-only commit on this branch (the
  operator's lane is the whole tree) passes land.py after this verdict.
- **NOTE 1** (the operator's cost 2, confirmed). The advice names `board.py facts`, and the pin e31e0af's board.py
  refuses it: "invalid choice: 'facts'" (`python3 .claude/board/board.py facts` here, V346). If the call lands before
  the own pin move past 870ea23: a refused role told to run `board.py facts` gets that error. The refusal's first
  half ("the value goes in the log with its time") still says what to do. 0 of 32 state commits since 870ea23 would
  have been refused, so the window's cost is small. Landing before or after that pin move is the operator's order.
- **NOTE 2** (the operator's cost 1 does not occur). builder-job-slots, -tmux-servers, -no-tmux and -audit-b hold
  neither `live_reader` nor `live_values` (`git show B:FILE | grep -c`: 0 and 0 each). A commit on one runs that
  branch's own lane_check.py, which has no call (land.py:113). At its landing the rebase comes first (:708, before
  :730), so the check runs with main's size_report. None of the six builder branches changes size_report.py or
  lane_check.py; builder-audit-b's only change among the three files is config.py's `land.verdict` line. Read, not
  run through a landing (R29: only the branch's role lands it).

## The plan's parts (R64)

- Design 3, the refusal and its words: in the build (.claude/lane_check.py), refused per #114 A (g5 red).
- Design 3, an import or config error fails, never passes: in the build (g6, g7 red).
- Design 3, its test (my #1425 LOW 2): in the build (tests/test_own_project.py).
- Its rows and the drill's manifest entry: in the build (notes/live-facts/lane-mutations.json, 7 rows).
- Design 4, Mishmeret's `.claude/skills/status-report/SKILL.md` item 4 (#1433 item 2): owed. The operator changes it
  with the pin move that brings `board.py facts` (#1479). At e24fe26 it still holds the inline `pin(tree)` (:39).
- Design 5, today's lines: sent (#1432, the operator's six). The lines left the operator's state in e36a1b5, and no
  state on main holds one.
- Files, README.md and docs/REFERENCE.md, "the read and the check": the read landed at 870ea23. The check's sentence
  is LOW 1.

## The search for what already does it (R5), and the size (R54)

- `size_report.live_values`, `STATE_GLOB`, `LIVE_ADVICE`: used, the one pattern. lane_check.py holds no pattern of
  its own.
- The lane check's diff walk: used. The call reads the loop's lines, and no second `git diff` runs.
- Importing a module from the committing tree inside lane_check.py: none before this one. The `sys.path` pattern is
  .claude/check.py's, land.py's and mishmeret_shim.py's.
- Net lines (`git diff --numstat dc55044 e24fe26`): .claude/lane_check.py +29 -1, tests/test_own_project.py +31,
  notes/live-facts/lane-mutations.json +14, the drill's manifest +8.
