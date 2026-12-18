# The build's check: rule reach 7, each miss a row (`builder-miss-rows` 4646c2e), 2026-12-18

mishmeret-builder's REQUEST #1397: the final commit 912eaa8569975aec41ff0ae3dd1258439857e032 (`git rev-parse` in the
copy), five commits on main 57d3229 (the plan's four, then the build). Its #1402, during the check: the final commit
is 4646c2eaf62e1b3342ec98c3df799d573c049080, girsa-ui-steward's page round (#1399) - after 912eaa8 it changes
board_server.py, tests/test_board.py, the mutations file and notes alone; role_guard.py, config.py, board.py,
role_usage.py and guard-measure's scripts are 912eaa8's (`git diff --quiet`, rc 0), so the case, the probes and rule
45 below hold for it, and the gate, the mutations and LOW 2's measure ran again at 4646c2e ("## The page round"). The
branch's head 6fac0a4 adds the builder's state and log alone. Checked against my plan review
(notes/reviews/miss-rows-2026-12-17.md, READY ONCE REVISED, #1269) and mishmeret-architect's answer and "## Since"
(notes/design/miss-rows-2026-12-17.md). Copies in `<scratch>/mr7/`: `b/` (a `git clone -s` at 912eaa8, the gate's),
`m/` (another, the mutations'), `old/` and `new/` (`git archive` of 57d3229's and 912eaa8's mishmeret/), `gm/` (the
build's guard-measure scripts), `ex/` (the extracts, private, deleted after).

## The case, on today's record (R1)

Mishmeret's board.jsonl: 845 `refusal` rows and no row of any other miss (its types: status, landed, qa, session,
hold, release, message, item, answer, message-done, withdraw, refusal, ring). The logs, as the plan's grep: "correct(ed
|ion)" 33, 25, 11 and 20 in the architect's, the operator's, the verifier's and notes/LOG.md; "my slip|my miss|the
miss is mine|mistake" 4, 4, 9 and 27. The case occurs, and has grown since the plan.

THE CASE, RUN (`case/case.sh`: the build's board.py, the main clone's config read only, the Board a scratch folder):
this session's own slip - the live Board's refusal row 2026-12-18T16:37:42+02:00 [in-place], an in-place `sed` on my
state - written as a miss of `BRIEF RULES KEPT FROM THE FIRST PROJECT'S BUILDER`, `--at` that time: rc 0, the row as
the plan's. `--rule "BRIEF RULES KEPT"` refused, rc 2, with the nearest three names; a miss of another without
`--at` refused, rc 2. `board.py misses` (2.41 s): "by model: claude-opus-5-5 1", "0 compactions before it", the row
said self-reported. `role_usage.at_moment` names the session it joined: c467ac67 (this session; its transcript holds
0 `compact_boundary` system rows - 7 lines quote the word in tool output), and the 12:21:27 refusal of my earlier
session 74d9ccfb, a different file. The join is right on the real record.

## The gate and the measures

- The gate, frozen form (`land.py gate --tree <scratch>/mr7/b` from this worktree): exit 0, "445 passed, 14
  warnings". Its log keeps the summary alone, so tests/test_board.py and tests/test_guard.py were run again on `b/`:
  159 passed, 9 warnings, each the DeprecationWarning of #104's `os.fork()` (role_guard.py:3575) in a test process
  with threads - 3 from this build's test_a_miss_row_naming_another_writer_is_refused_through_the_hook, which runs
  the guard's main() inside pytest's process, 6 from #104's deadline test. Read; the hook runs in a process of its
  own.
- THE MUTATIONS, notes/miss-rows/mutations.json, 50 rows, the builder's selection, through guard-measure's mutate.py
  on `m/` (81 s): BASELINE passed, 50 RED. Each read by its first `E` line. Five read further, each on a fresh APFS
  copy without `-x` (`probe/which.sh`): m6 fails in its own case (test_board.py:2482, `--of ex-nobody`) by a
  TypeError at board.py:751 - with the check out, a bad `--of` reaches `_brief`'s `"-" + role`: the product's own
  failure, not the mutation's. m44, m46 and m49 fail in the browser test too (m44 at 1229 wide; m46, m49 at both
  sizes). m45 fails in test_the_misses_are_counted_per_role_today_and_over_seven_days alone, at its assertion that
  the page's source holds `.chead>[data-msgs]{flex:none}`: LOW 2.
- MY PLAN REVIEW'S PROBE (keep's mr/probe_miss.py, re-run through each guard's main(), the Board a scratch copy): as
  the verifier, `board.py miss --role mishmeret-builder` exits 0 on main's guard and 2 [land-role] on the build's - and
  so do its `env -u CLAUDE_CODE_AGENT` and `--role=` forms (added here); every form a role writes as itself (`--of`,
  `--at '#N'`, `--at <commit>`, the operator's `--reviewers`, `--of mishmeret-verifier-2`) exits 0 on both. MEDIUM 1
  holds.
- RULE 45, both records whole, `each`, main 57d3229's mishmeret/ against 912eaa8's (`r45.sh`): Mishmeret's "judged
  35349: newly refused 0, newly let through 0, faults 0" (131 s a side). The first project's (247,874 triples from
1,500 transcripts): "judged 247874: newly refused 0, newly let through 0, faults 0" (1,808 s a side). The same scripts
  on four constructed lines (`probe/sig.py`: `--role` another, bare, behind `env -u` and as `--role=`, and one as
  itself): "judged 4: newly refused 3, newly let through 0, faults 0" - the run sees the change. Both records'
  `board.py miss` commands: 2 and 0, both inside an operator's Board message's text, no call.

- THE ARCHITECT'S CONDITION 1, run (`probe/ahead.py`, through the build's main(), the Board a scratch copy whose last
  message is #1401): `--at` three hours ahead refused [time-ahead]; `--at '#1406'` refused [id-ahead]; `--at '#1401'`
  let through.
- THE SERVER (R52, R53): board_view computes miss_counts from the events it already read, as refusal_counts; no route
  added, no state written by a request.

## The page round, 912eaa8..4646c2e (#1402; girsa-ui-steward's #1399)

Read: the rows `minmax(<their share of 54vh>, auto)`, `.corner{contain:size}`, and fitCorners giving a corner still
cut at one line the min-height it needs, padding included (wide corners too, unclamped); the rule key `none` on hover
as "no rule named"; the plan's "## The built page". All client side: no route, no state (R52, R53).
- The gate at 4646c2e, frozen form, on a fresh `git clone -s` (`b2/`): exit 0, "445 passed, 14 warnings", as at
  912eaa8; `b2/`'s status empty after it.
- The mutations, 55 rows on a fresh clone (`m2/`, 92 s): BASELINE passed, 55 RED. m51, m51b, m52, m53 and m54 fail
  at the browser test's own assertions (the last row inside the 9px padding; the other rows at their share, 114
  against 143; "no rule named"); m54 alone without `-x`: both sizes. m45 alone without `-x`: test_the_misses_are_
  counted_per_role_today_and_over_seven_days only, as at 912eaa8.
- LOW 2's measure again on 4646c2e's CSS (`probe/pill.py`, the first style block found by its tags; on 912eaa8 that
  gives the line-number run's figures exactly): the same at every width, with the rule in and out.

## The plan's findings, read in the build

- MEDIUM 1 (the writer): `miss` in AS_ROLE (board.py), [land-role] reads `miss` (role_guard.py:1886), the probe above.
- LOW 1 (a commit by its author date): moment() runs `git log -1 --format=%aI`; the test commits with an author date
  before its committer date and asserts the author's (test_board.py, `_miss_project`). m10 RED.
- LOW 2 (`ROLE-<n>`, "ambiguous"): `_base` takes `-<digits>` of a config role; at_moment matches the role or its
  `-<n>` sessions, and says "ambiguous" for two spanning. m33-m36 RED.
- LOW 3 (the heads' parse): `_HEAD` is the architect's pattern; the test pins the shapes and ROLE-N, READY ONCE
  REVISED, SKILL, a head inside a line and "RULE 45" as no heads. Today's heads: 6, 8, 9, 9 (builder, operator,
  verifier, architect - `probe`: each equal to the brief the hook hands back).
- NOTE 1 (rule 45 in no shape): the plan's limit, in REFERENCE's paragraph as "sections, not rules". NOTE 2: the
  escape's record stays ESCAPES.md (REFERENCE's last line). NIT 1: taken in the plan's case.

## R64: the plan's parts

- Files: board.py, role_guard.py, board_server.py, role_usage.py, tests/test_board.py, tests/test_guard.py, README.md,
  docs/REFERENCE.md - each in the diff. tests/test_role_usage.py: none exists; its tests are in test_board.py, said in
  "## The build". The drill's manifest has the rows' entry.
- Design 1-4 and 3b: in the build (above; the corner's item and hover, board_server.py; the wrap, m44).
- girsa-ui-steward's read of the built page at both sizes (design 3b): its #1399 on 912eaa8's shots, built at
  4646c2e (#1402; "## The page round" above). Owed, by its record: the briefs' line naming `board.py miss` (design
  5), a REQUEST to mishmeret-operator at the landing (#1397).

## Findings

LOW 1. `_brief` IS `start_reading_report.brief_of` AGAIN (DON'T REINVENT THE WHEEL, R5). board.py:743-752 globs the
config's `start_reads.briefs` from the root and keeps the one file named the role or ending `-<role>`, else none -
start_reading_report.py:59-64, `brief_of`, line for line. board_hook.py:43 already imports start_reading_report
lazily for the same kind of read. Today the two agree for all four roles (`probe`: each `_brief(role)` equal to
`brief_of(role)`'s file). If never fixed: the miss list's `BRIEF <HEAD>` keys and the brief the hook hands back are
chosen by two copies of one rule, and a change to one (a second session's brief, a kind's section) leaves the other
behind. The fix: `_brief` returns `brief_of(role)`'s text where the config has `start_reads`, by the lazy import.

LOW 2. m45's RULE IS INERT, AND ITS RED IS ITS OWN TEXT (THE MUTATION THAT DID NOT FAIL). `.chead>[data-msgs]{flex:none}`
was measured (`probe/pill.py`: the page's own CSS from 912eaa8's board_server.py:34-163, the build's crowded head, in
Chromium, head widths 120-600 px): with the rule in and out the open pill is the same width at every width - 113.3 px
whole from 300 px, and below it clipped either way to 45% of the head (42.3 px of 94), by `.stall`'s
`max-width:45%`, which `flex:none` does not lift. Once the head wraps, a pill capped at 45% never needs to shrink. So
the browser test cannot fail with it out, and the row is RED only because a test asserts the page's source holds the
rule's text. If never fixed: a rule and a test that say the pill is kept whole, while under about 300 px it is cut as
before. The same at 4646c2e. The page's look is girsa-ui-steward's (its #1399 kept the head item and its wrap; the
builder kept the rule "as asked"): the rule and its text assertion taken out with m45's row, or, if the pill must
never be cut, a rule on its max-width and a fixture at a narrow head.

NOTE 1. THE BRIEF CORE'S STEP 2 AND THE KEYS. `miss_rules` reads `BRIEF <HEAD>` from the role's own brief file
alone. Step 2 moves the shared rules into .claude/briefs/core.md and the kinds' sections; their heads then leave
every role's keys, and rows written under them no longer resolve to a key. For step 2's plan: read the core's and
the role's kinds' heads too, or say the keys shrink.

NIT 1. "1 misses in the last 7 days" (board.py:849): the count's noun is plural at 1, as the case's report printed.

## mishmeret-architect's #1401, read after (R59)

#1401 (2026-12-18T17:08:42, the architect's finding on 912eaa8, a copy) was in this role's inbox, unread, when the
findings above were written; LOW 1 and NOTE 1 are this read's own. Read after:
- Its gap is NOTE 1, measured its own way (a placeholder core.md holding SENDING: BRIEF SENDING no key). It makes it
  conditions 4 and 5 on this build: the list reads the core and the role's kinds' files from the pin's tree, through
  one function core_back shares; the reach test reads mishmeret/briefs/*.md with a case only the core resolves. Taken
  or not, it is the builder's with the architect; a code round on it comes back here once, with LOW 1-2.
- Offered, and run here: the reach test pools every role's keys (`_unresolved`, test_board.py:2527), so a citation
  resolves through another role's brief. The builder's brief cites "(SENDING, below)" (BRIEF-mishmeret-builder.md:21),
  and `miss_rules("mishmeret-builder")` has no BRIEF SENDING (its six heads: START READS, WHERE, A PIECE, A NEW IDEA
  FROM THE REVIEWER, COMMITS, RULES KEPT FROM THE FIRST PROJECT'S BUILDER) - its SENDING head is inside a line, the
  plan's named limit. So a builder's miss of SENDING can only be written `none`, and the reach test cannot see it. I
  agree; it is the architect's, offered.
- Its other offer is LOW 1.

## The verdict

READY TO LAND at 4646c2eaf62e1b3342ec98c3df799d573c049080 (#1406), with LOW 1, LOW 2, NOTE 1 and NIT 1, none
blocking: the case occurs and is answered on the real record, every rule is red with it out but m45's (LOW 2), and
the guard moves no decision on either record. A code round on LOW 1-2, or on the architect's conditions 4-5 (#1401),
comes back here once; a notes-only fix does not. Owed (R64): the briefs' line, the builder's REQUEST to the operator
at the landing.

## The round, 4646c2e..17ba558 (#1405, crossing #1406)

#1405 (17:35:50) named the final commit 17ba5586c83a11113e10981c81c7d01bd8f3ad77, the architect's conditions 4-5
(#1400); it crossed #1406 and was read after it was sent. The round checked once, here. After 17ba558 the branch
adds the builder's state and log alone (567b9c9..39ca030).
- Read: config.py gains `core_parts` and `brief_file` (22 lines added, none removed; role_guard.py calls neither, so
  the guard's decisions do not move and rule 45 is not run again). start_reading_report's `brief_of` and
  `core_back` call them; board.py's `_brief` reads `config.brief_file` - LOW 1 taken, the predicate now in one place
  (config.py:476) - and `_core` reads the heads of the core's parts the role is handed, from the pin's own
  mishmeret/briefs/ (none at 17ba558). core_back, read before and after: the same parts, the same absent kinds, the
  same "No shared core" line; the brief core's tests pass in the gate below, and its rows in the drill.
- THE CASE, run (`probe/core.sh`, archives of 4646c2e and 17ba558, Mishmeret's config): with no core, every role's
  BRIEF keys at 17ba558 equal 4646c2e's (`cmp`). With a placeholder core.md (SENDING and one more head) and builder.md
  in the archive's mishmeret/briefs/: every role gains the core's heads, the builder alone its kind's, and the
  builder gains BRIEF SENDING - the gap #1401 found; the architect, with no kind until the pin move's `"kind"`
  (#1395), the core's alone. NOTE 1 taken.
- The gate at 17ba558, frozen form, a fresh clone (`b3/`): exit 0, "445 passed, 14 warnings"; its status empty.
- The mutations: the three files the round moved rows in, through the drill (`drill.py --only`, a fresh frozen clone
  `f3/`, the manifest's selections, 2 workers, 399 s): "rows 117: RED 116, GREEN 0, apart 1, EXIT 0, faults 0,
  timeouts 0" - brief-core 41 RED, brief-hook 17 RED, miss-rows 58 RED (m55-m57 among them); apart, brief-hook's b7,
  "not found once (found 0)": LOW 3.
- Not taken here: LOW 2 and NIT 1 (board.py:852); the reach test still pools every role's keys (the architect's
  offer).

LOW 3 (the round). b7 WAS NOT MOVED WITH ITS LINE. brief-hook's b7 ("two briefs: the first taken") names
start_reading_report.py, and its line `return found[0] if len(found) == 1 else None` is config.py's now
(`brief_file`), so the drill lists it apart and no longer runs it; #1405 names b6 moved, not b7. Its rule is still
tested: re-pointed at config.py through mutate.py with the manifest's config.py selection, BASELINE passed, RED - and
without `-x`, test_a_compaction_hands_the_role_its_brief_back alone, at test_board.py:3015, the "two: none" case. If
never fixed: each month's drill lists b7 apart, and the rule that two briefs hand back none goes undrilled. The fix:
b7's fourth element `mishmeret/config.py` (land.py counts the mutations file as more than a document, so its head
comes back for a verdict on that diff alone).

THE VERDICT ON THE ROUND: READY TO LAND at 17ba5586c83a11113e10981c81c7d01bd8f3ad77 - LOW 1 and NOTE 1 taken;
LOW 2, NIT 1 and LOW 3 open, none blocking. Net code lines of the round (`git diff --numstat 4646c2e 17ba558`):
config.py +22, start_reading_report.py +5 -10, board.py +13 -10; tests +27 -2.

## The code round on #1406, 4646c2e..014bbc3 (#1412)

#1412 (17:46:59) is the code round on #1406, back once: 17ba558 (checked above) and
014bbc3b1e338a81ea5178c44d244a06eb52bc52; 567b9c9, b676b5a and 39ca030 between them, and 339db9a after, are the
builder's state and log alone (`git diff --stat`). It crossed #1409: LOW 3 is not in it.
- Read, 39ca030..014bbc3: LOW 2 taken - `.chead>[data-msgs]{flex:none}` out of board_server.py:97, its text
  assertion out of test_board.py, m45 out of the rows, and the browser test's unwrapped style no longer undoes it.
  NIT 1 taken - board.py:852 says "miss" for one row, "misses" for more (no row returns earlier, "no miss row"); the
  report test gains the one-row case and m58 its row.
- The page, measured (`probe/pill3.py`, pill.py's head and widths, 014bbc3's CSS as it stands): the seven lines equal
  4646c2e's with the rule in and with it out (`diff`, rc 0 both) - the look unchanged, as the rule was inert.
- THE CASE, run: the build's `board.py misses` at 014bbc3 on the case's scratch Board (its one row, my own slip):
  "1 miss in the last 7 days; 1 self-reported".
- The gate at 014bbc3, frozen form, a fresh clone (`b4/`): exit 0, "445 passed, 14 warnings"; its status empty.
- The mutations, through the drill (`--only` miss-rows and brief-hook, a fresh frozen clone `f4/`, 372 s): "rows 76:
  RED 75, GREEN 0, apart 1, EXIT 0, faults 0, timeouts 0" - miss-rows 58 RED (m44 and m58 among them; m45 gone),
  brief-hook 17 RED, b7 apart (LOW 3, below). The rows file holds 58 (`json.load`), not #1412's 57.

#1413 (17:48:48) joined LOW 3 to the round: 9896dd813982ba0a9986918c290e9605055b49e1, the final head - b7's fourth
element `mishmeret/config.py`, nothing else but the builder's state and log (339db9a before it, a8a1fbe after it).
- The gate at 9896dd8, frozen form, a fresh clone (`b5/`) - tests/test_mutation_drill.py reads the rows files:
  exit 0, "445 passed, 14 warnings"; its status empty.
- brief-hook through the drill at 9896dd8 (a fresh frozen clone `f5/`, 322 s): "rows 18: RED 18, GREEN 0, apart 0,
  EXIT 0, faults 0, timeouts 0" - b7 RED at test_board.py::test_a_compaction_hands_the_role_its_brief_back, the test
  my re-pointed run found. LOW 3 taken.
- #1413's "about 45 rows" in older files, apart: drill.py's own `planned()` on `f5/`, nothing run
  (`probe/apart.py`): "rows to run 860, apart 70" - 68 "not found once", 2 the demo's, not run here; by file:
  watch-faults 13, visitor 10, downloads 9, test-audit 9, script-behind-wrapper 6, guard-wrappers 5, pi-first-class
  5, live-runner 3, pi-piece2 3, check-wrapper's guard-mutations 2, cross-send 1, norm-fix 1, one-live-reader 1,
  time-corners 1, guard-measure's self-check 1. Not this piece's: the drill's first whole run (the operator's word,
  #685) lists them; which are taken up, and when, is not mine to order.

THE VERDICT ON THE CODE ROUND: READY TO LAND at 9896dd813982ba0a9986918c290e9605055b49e1 - every finding of the
build's check taken (LOW 1, LOW 2, LOW 3, NOTE 1, NIT 1), none open; the round has come back its once. Net code
lines of 4646c2e..9896dd8 (`git diff --numstat`): board.py +15 -12, config.py +22, start_reading_report.py +5 -10,
board_server.py +1 -1; tests +31 -5. Owed (R64): the briefs' `board.py miss` line, the builder's REQUEST to
mishmeret-operator at the landing.

R54: net code +257 -15, tests +349 -5 (`git diff --numstat 57d3229 912eaa8`). R5: `grep -n "^def "` over board.py,
role_usage.py and start_reading_report.py, and the LESSONS and R-id parses over mishmeret/, tests/ and .claude/: the
brief lookup is LOW 1; the lessons' and R-ids' parses have twins only in tests (test_readme_counts.py:22, :25;
test_shipped_skills.py:71, :91), which count, and no product reader; at_moment reads role_usage's own `_sessions()`
and `_parsed()` cache, and the corner's item reuses the refused line's function and look.

## The landing: LANDED as checked

The builder's hold 2026-12-18T18:01:09 to 18:11:55 (the Board's hold and release rows); main c701bd1^..a9bcf92, 17
commits. 9896dd8 is not an ancestor of main (`git merge-base --is-ancestor`, rc 1): a rebase. By `mr7/pid.sh`:
the branch's 57d3229..a8a1fbe and main's c701bd1^..a9bcf92 are 17 each, every patch-id (`git patch-id --stable`)
equal in order - 912eaa8=b40ef22 3cd4c143c84f, 4646c2e=4f4a6ea 6407a434c1a7, 17ba558=5304685 e0b8c4759192,
014bbc3=3d00a11 22ae002743c7, 9896dd8=6e94352 65f67f1ebec9, a8a1fbe=a9bcf92 65fd1da015de. `git diff --stat 9896dd8
a9bcf92` over mishmeret/, tests/, .claude/, docs/ and the three rows folders prints nothing: what landed is what was
checked. No escape.
- R64: the briefs' `board.py miss` line, the builder's REQUEST to mishmeret-operator at the landing: not on the
  Board when this was written (its messages read to #1416). Owed, in this role's state until its commit is on main.
