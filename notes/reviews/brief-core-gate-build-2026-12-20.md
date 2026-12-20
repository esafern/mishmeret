# The brief core's gate: the build's check - mishmeret-verifier

The build: branch builder-core-gate at its final commit ac650f1333eb91214c93a2bb9ffc33f82f5fec99, on main db93f02. It
holds the code (9efbcd7), the plan revised on my #1547 (067fa36) and the plan's build record (ac650f1); asked in #1551.
The plan's review: notes/reviews/brief-core-gate-plan-2026-12-20.md (READY ONCE REVISED, #1547). Its revision is read
here, once.

Copies, in the session's scratchpad (`<scratchpad>/c4`): `s`, `mu`, `m`, clones at ac650f1 (`git rev-parse` in each);
`p`, `git archive ac650f1 mishmeret LESSONS.md` with `git archive 0db9b6a mishmeret/briefs` added (the core step 2
ships). The probes: `c4/case.py`, `c4/named.py` (with `own-brief.md` and `named-brief.md`), `c4/mutations-extra.json`.

## What I ran

- THE SUITE: the builder's brief's command on `s` gave "457 passed, 13 warnings in 353.26s", rc 0, none skipped. That
  is the builder's count. The warnings are the shipped skills' "re-read" notes, link_skills.py among the scripts named.
- THE LANE CHECK: `lane_check.py mishmeret-builder --range db93f02..ac650f1` from the main clone found 12 paths,
  PASS. Its `--plan` reads the plan from the folder it runs in, and main has none there, so I ran it without; the plan
  at ac650f1 has its `## The case`.
- THE BUILDER'S MUTATIONS: its gate/mutations.json, copied, through guard-measure's mutate.py on `mu` with its own
  arguments (`tests/test_shipped_skills.py -q -x -p no:warnings -k four_parts`). The baseline passed, and all seven
  rows were RED, each at its own reader's assertion, as the builder reports:
  - the linker: ('board', '')
  - core_parts: ('board', 'core_parts')
  - core_back: ('board', 'core_back')
  - board_hook's branch: ('start_reads', "No shared core handed back after the compaction (ConfigError ...")
  - the report: its first line is not the parts' line
  - setup: ('board', ...), a template written
  - lacking() finding nothing: at the linker's assertion
- TWO OF MINE, aimed at decisions the rows leave (`mutations-extra.json`, over tests/test_shipped_skills.py and
  tests/test_setup_project.py whole):
  - The report gated on the link alone, not with `--pin-core`: RED at test_setup_project.py:364
    (test_sessions_give_the_project_an_agents_sh_it_can_run), "FAULT book-builder: its START READS line does not
    name the shared core". I read it in the mutant with `pytest -rf`.
  - link_skills.taken taking every skill: RED, `assert ['mishmeret-l...meret-review'] ==
    ['mishmeret-p...meret-review']`.
- THE CASE (`c4/case.py`, rc 0, pin `p`):
  - SETUP, from the clone `m`, with `--commit 0db9b6a --sessions --write` (rc 0). It said "the config lacks the parts
    the shared core needs (board, landing): no `--core` entry and no brief template are written ...". It wrote no
    notes/, and its only compact entry is `--brief`. Its own check: "no fault", "(the shared core: this config lacks
    the parts it needs (board, landing) - none is linked ...)".
  - THE LINKER (rc 0) made no .claude/briefs/. The skills are as before: push-and-pin, review, sessions.
  - THE CHECK, plain and with `--pin-core`: the parts' line and no core fault. The rc 1 is my probe brief's own
    entry: "notes/STATE-ga-builder.md names no file".
  - THE HOOK's `--core`, run by its entry for ga-operator and ga-builder: 133 characters, "No shared core for this
    project: its config lacks the board, landing parts the core needs (config.CORE_PARTS) - nothing more to read."
    With start_reads taken out: 146 characters, "... lacks the board, landing, start_reads parts ...". #1547's LOW 1
    is fixed.
- THE THREE REAL CONFIGS, read only, each operator through pin `p`'s hook `--core`:
  - Mishmeret's (mishmeret-operator) and Girsa's (girsa-operator): 6,973 characters each, the core and the operator's
    section whole, as before the gate.
  - Norm's: "No shared core for this project: its config lacks the landing, start_reads parts ...".

  So the gate cuts no project that has the core today, and gives Norm its line until its step 3.

## Findings

LOW 1. IN A PROJECT THE GATE CUTS, A BRIEF THAT NAMES THE CORE IS REPORTED "NOT LINKED YET", AND NO START LINKS IT.
Where the config lacks a part, report() sets the core to None (start_reading_report.py:194). `_shipped(None, name)` is
True for any linked name (:153-154, unchanged; docs/REFERENCE.md:542-543, "any, with no core"). So an entry naming
`.claude/briefs/core.md` or a kind's file reads "not linked yet" (:231), never "names no file". Run (`c4/named.py`):
on the case's project, which has no board or landing part, ga-operator's brief names `.claude/briefs/core.md,
.claude/briefs/operator.md, .gitignore`. Plain and with `--pin-core` alike, the check prints "(the shared core: this
config lacks the parts it needs (board, landing) - none is linked ...)". On the same screen it prints "BRIEF-ga-operator
... .claude/briefs/core.md not linked yet, .claude/briefs/operator.md not linked yet", with no fault for either. The
linker, run again, made no .claude/briefs/.

Seen if never fixed: a project that loses a part, or whose brief was written by hand from the README, keeps a START
READS line naming two files no start makes, while the check says the next start makes them. Reach: none on record.
Norm, the one config the gate cuts, has no start_reads, so no check runs there. Asked of the builder: under the gate, a
`.claude/briefs/` entry is what it is with a core and no link, a fault; the remedy is yours. It does not block.

NIT 1. push-and-pin's step 8 (SKILL.md:46-47) says such a config "gets no core, and the check says which parts and
faults nothing". The check still faults a brief's other entries (the case above: "names no file"). "Faults nothing
against the core" says what it does.

## The plan's parts (R64)

- THE FILES LIST: each path is in the diff, 12 in all. They are config.py, board_hook.py, link_skills.py,
  start_reading_report.py and setup_project.py; tests/test_shipped_skills.py, tests/test_board.py and
  tests/test_setup_project.py; README.md, docs/REFERENCE.md and push-and-pin's SKILL.md; and the plan itself.
- THE DESIGN'S CONDITIONS:
  - 1: config.CORE_PARTS and config.lacking().
  - 2a: link_briefs(top, cfg).
  - 2b: core_parts' gate, with no_core() in board_hook.back before its import (board_hook.py:45-47) and in core_back.
  - 2c: report()'s gate and line.
  - 2d: brief_parts' gate and line.
  - 3: the walk, and test_board.py's split. Its core_back assertions run on a config with the four parts; the hook's
    `--core` on the config with no Board part gives the gate's line.
  - 4: mishmeret/briefs/ is not in the diff, so the core's text is unchanged.
  - 5, the order: owed. The operator's step 2, rebased onto this landing, comes back to me once (#1533; my state's
    item 00).
- #1547'S REVISIONS, read in the build: LOW 1 (no_core() before the import; the walk runs the hook by its entry,
  start_reads included); LOW 2 (REFERENCE.md:518-543 and push-and-pin's step 8); NOTE 2 (core_parts asserted itself);
  NIT 1 (the case's wording). NOTE 1 is left, as the builder said in #1550.

## The wheel (R5) and the net lines

- lacking() is link_skills.taken's reading, moved to config.py, and taken now calls it (link_skills.py:33): one
  reading of a part. no_core() is the one line, given by board_hook.back and by core_back. The linker, the report and
  setup each word their own line from lacking()'s parts: one call each, no second list. Searched with `git grep` of
  `PARTS`, `fields[0] in` and `" in cfg"`, as at the plan's review: no second reading.
- Net lines, by `git diff --numstat db93f02 ac650f1`:
  - code (mishmeret/*.py): +53 -15, net 38
  - tests: +129 -21, net 108
  - docs and the plan: +149 -17, net 132

## The verdict

READY TO LAND at ac650f1333eb91214c93a2bb9ffc33f82f5fec99. LOW 1 and NIT 1 do not block. LOW 1's fix is the builder's
to time: before this lands (its round back to me once), or after, as a small piece of its own.

## The round at 047b31b (#1555)

The gate landed first, as 62fce4a and e255a08. `git patch-id --stable` gives 62fce4a the code commit's id
(9efbcd7's, 18d32b12...), and `git diff --stat ac650f1 e255a08` holds notes alone. The round is builder-core-gate-round
at 047b31be38833e31596bf8cce5f47cea3280b6b0, one commit on main e255a08: 4 paths, +10 -3. Its copies
(`<scratchpad>/c5`): `s` and `mu`, clones at 047b31b; `p`, `git archive 047b31b mishmeret LESSONS.md` with 0db9b6a's
mishmeret/briefs/ added.

- LOW 1, FIXED. start_reading_report.py:232 now reads `not gone and _shipped(...)`. My probe (`c5/named.py`, with the
  round's pin, on c4's project) prints, plain and with `--pin-core` alike: "FAULT BRIEF-ga-operator:
  .claude/briefs/core.md names no file" and the same for operator.md, beside the parts' line. The walk gains a brief
  naming the core (tests/test_shipped_skills.py:303). The builder's row (gate/mutations-round.json, the fix taken
  out, through mutate.py with `-k four_parts -x` on `mu`): baseline passed, RED at that assertion alone, "('board',
  'unlinked', [])". docs/REFERENCE.md:543-544 says it.
- NIT 1, FIXED. push-and-pin's SKILL.md:47 reads "faults nothing against the core".
- THE LANE CHECK, `--range e255a08..047b31b`: 4 paths, PASS.
- THE SUITE, the builder's brief's command on `s`: "457 passed, 13 warnings in 362.12s", rc 0. The builder ran
  only four files (88 passed).

READY TO LAND at 047b31be38833e31596bf8cce5f47cea3280b6b0. Net code lines: +2 -1 (1) in mishmeret/*.py, tests +5,
docs +3 -2. The fix uses the report's own `gone`; it adds no reading of its own.

## After the landing: the drill's rows on the code the gate changed (found at step 2's round, #1556)

The step 1 rows of the files the gate rewrote were not run again at the gate's check: I re-ran its own seven rows
only. Run now, at e255a08 (a clone, `<scratchpad>/c6/g`; `drill.py --only notes/brief-core/mutations.json
notes/miss-rows/mutations.json`, 1 worker): 99 rows, RED 92, GREEN 3, apart 4. At eeb54c1, before the gate, all were
RED (V359). The same rows at 9f38777 (step 2 on the gate) give the same.

LOW 1. THREE OF SETUP'S DECISIONS ARE NO LONGER SEEN BY ANY TEST. Each row is GREEN at e255a08 in its selection
(tests/test_setup_project.py), and at 9f38777 over every test file that runs setup (mutate.py over test_pi_piece,
test_pi_role, test_sessions, test_setup_project, test_shipped_skills and test_reports whole; test_visitor needs a
repository, and it reads no brief line, test_visitor.py:240):
- c29, "a failed check said as no fault": setup_project.py:432, `said = "no fault" if r.returncode == 0`. Seen if it
  breaks: setup at a pin move prints "no fault" while the check has faults (push-and-pin's step 8 reads that line).
- c41, "setup's check reads the project's link": setup_project.py:428, `"--check", "--pin-core"`. Seen if it breaks:
  a pin move checks the briefs against the project's old link, not the new pin's core (my MEDIUM 1 on 7293ffb).
- c26, "a template over the project's own": setup_project.py:276. Seen if it breaks: an extra "KEPT ... the project's
  own, not replaced" line for each brief. The writer keeps the file (:409-412).

The cause: the gate's tests/test_setup_project.py. Its guard-alone runs now write no template and fault nothing,
which is right. The template path moved to a kept config with the four parts, but the old assertions on setup's check
(its faults with `--pin-core` and no link made) and on a project's own brief went with the guard-alone runs and were
not carried there. Asked: a setup run on a config with the four parts that pins each again. That is a project's own
brief at the glob's path, and a brief not naming the core faulted by setup's own `--pin-core` check before any link.

LOW 2. FOUR STORED ROWS NO LONGER FIND THEIR LINE, AND ONE IS SEEN ONLY BY THE WHOLE SUITE. Each line was rewritten by
the gate:
- c23 `("--core", True)`, now setup_project.py:258 `("--core", not gone)`
- c31 link_briefs's core test, now link_skills.py:78
- c38 `if pin_core else core_of(repo)`, now start_reading_report.py:195
- m55 core_parts' core.md test, now config.py:484

c2 ("--core hands back the brief") is RED only outside its selection: the whole suite at e255a08
(test_pi_role.py's compaction test), and the walk at 9f38777 over the whole files. Its selection's hook run now
gets the gate's line before the mutated line.

Seen if never fixed: the next monthly drill reports four rows apart and c2 as seen only by the whole suite. Asked: the
four re-pointed in their own mutations files (their owner's), and the brief-core entry's board_hook.py selection in
manifest.json widened to the walk (tests/test_shipped_skills.py -k four_parts).

Neither blocks what has landed: the code is right. Both are tests and rows. They are owed by the builder, and come back
to me once. Once fixed, LOW 1's three rows are a row of notes/reviews/ESCAPES.md (the drill's step 5): they escaped
the gate's check, mine included.

## The drill round at 3fc03d0 (#1574)

builder-core-gate-drill at 3fc03d020953ec705dc5e857f8904933603cda98: two commits (36557a1, 3fc03d0) on main eb0e333,
before step 2 landed. Step 2 landed as c72100c and dbb4eb9, with 988698c's and 9f38777's patch-ids. The copies
(`<scratchpad>/c7`): `s` and `d`, clones at 3fc03d0; `y`, a clone of main dbb4eb9 with both commits applied
(`git cherry-pick -n`).

- LOW 1, FIXED. The kept four-parts run in tests/test_setup_project.py now writes `transcripts`, so setup's own check
  runs, and a project's own brief at the glob's path. It asserts the brief untouched and unnamed in setup's output
  (c26), and setup's check "its faults" with the core's FAULT line for it (c29, c41).
- LOW 2, FIXED. c23, c31, c38 and m55 are re-pointed at the gate's lines. c14 is re-pointed too: the gate's round
  rewrote its line after my run, and the builder's drill found it. brief-core's board_hook.py selection now includes
  the walk.
- THE DRILL (`d`, `drill.py --only notes/brief-core/mutations.json notes/miss-rows/mutations.json`, 2 workers): 99
  rows, RED 99, GREEN 0, apart 0.
  - c26, c29 and c41 are RED at test_setup_project.py's
    test_setup_writes_what_the_guard_needs_and_never_a_projects_own_file. That test let them pass at e255a08, and the
    round adds only these assertions to it.
  - c2 is RED in its selection, at the walk.
- THE SUITE on `s`: "457 passed, 13 warnings in 352.59s", rc 0. Main's 463 holds step 2's tests, which this branch
  predates.
- ON MAIN, with the round applied (`y`): test_setup_project, test_shipped_skills, test_shipped_core, test_reports and
  test_mutation_drill, 30 passed.
- THE LANE CHECK over eb0e333..3fc03d0, with the range's messages and `--because "Board #80 A"`: 4 paths, PASS. The
  manifest is outside the lane, on the reviewer's word (#80 A, the drill).

READY TO LAND at 3fc03d020953ec705dc5e857f8904933603cda98. Tests and rows only: +20 -9, no code line. Owed, mine:
LOW 1's row of notes/reviews/ESCAPES.md when this lands.
