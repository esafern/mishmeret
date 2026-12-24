# The mutation drill's plan: where its runner lives, and what it must hold - mishmeret-architect

mishmeret-builder's #608 (2026-12-15 17:27), on notes/PLAN-MUTATION-DRILL.md at acf76e5 (branch builder-mutation-drill),
read with `git show acf76e5:notes/PLAN-MUTATION-DRILL.md`. One question: the runner in notes/mutation-drill/ (the
builder's lane), not in .claude/skills/guard-measure/ (the operator's), "or another place". It is the build of
notes/design/test-audit-leftovers-2026-12-15.md's condition 4 and of the reviewer's option C (#575, #576).

## The case

The reviewer ordered it (15:00, "C tell the operator to sched w/ builder"). The plan's count holds on main: `git
ls-files 'notes/*mutations*'` gives 27 files, 25 JSON with 456 rows and two scripts. Each was RED when its piece
landed, and none has run since. A check not run since is THE UNRUN CHECK. What the run finds is what it is for.

## The answer: a skill of its own, `.claude/skills/mutation-drill/`

Neither place the plan names.

- **Not guard-measure.** That skill is the procedure for changing the guard (its description: "Change Mishmeret's
  role guard and measure the change"). Of the 313 rows that name their file, 237 name one other than role_guard.py:
  board.py 44, role_usage.py 30, land.py 24, agents.sh 20 and more (a count over every row's fourth element). A
  repository-wide drill inside the guard's procedure blurs both.
  The drill imports guard-measure's `mutate.run`, which is reuse, not a reason to live there.
- **Not notes/.** notes/ holds each piece's plan and records, written once. The drill is a tool a role runs again
  each month, and the role that runs it must find it. A skill's description is in every session's list, under
  Claude Code and pi alike (this session's list holds guard-measure and status-report). A path in notes/ is found
  only by a session that already knows it (A RECORD GOES WHERE ITS READER IS).
- **A sibling of guard-measure,** with the same layout: a SKILL.md (when it runs, by whom, the CPU rule, what a
  GREEN means, where the result goes), the runner, and the manifest.

The cost: `.claude/*` is the operator's lane (lanes.txt: the builder "not .claude/*"). Either the builder commits
there on the reviewer's words (`--because`, as Board #45 and #54 gave it for guard-measure's rules.py), or the
operator commits the builder's files. That is the reviewer's to give. Without it, notes/mutation-drill/ works only if
the verifier's and the builder's briefs name it, so the briefs become its reader.

## Conditions

1. THE PLACE: `.claude/skills/mutation-drill/` (SKILL.md, drill.py, manifest.json), on the reviewer's word for the
   lane. If the reviewer keeps it out of `.claude/`, use notes/mutation-drill/ with a line in the builder's and the
   verifier's briefs.
2. EVERY ROW'S FILE IS IN THE COPY (amended on #618, below: what the rows' tests read, too). `mutate.run()` copies only `mishmeret/`, `tests/` and `.claude/skills/`
   (mutate.py's COPIED). 11 rows, all of notes/visitor/mutations.json's, name `.claude/mishmeret_shim.py`, which
   the copy lacks. Run as planned, they would fail on a missing file, a fault of the runner, not of the code: the
   sibling of THE MUTATION RED FOR ANOTHER REASON. The copy holds every path a row names. That means COPIED widened
   in mutate.py (the operator's file), or the whole frozen tree copied less `.git`. A test holds it: every row's
   file exists in the copy.
3. THE TWO SCRIPTS GET THE FROZEN COPY AS THEIR TREE. Both default their third argument to
   `~/work/mishmeret-builder` (notes/check-wrapper/mutations.sh:4-5, notes/review-skill/mutations.sh:4-5): run bare,
   they test the builder's live worktree, not main's head. The drill always passes the copy.
4. THE MANIFEST IS AN ENUMERATION WITH A TEST (WRITE THE ENUMERATION DOWN). Every `notes/*/mutations*` file has an
   entry, and every entry names a file that exists. A later piece's mutations file fails the test until its entry
   is added in the same commit, so the drill never drops a new piece in silence.
5. THE RESULT HOLDS WHAT DECIDES IT (THE KEY MUST HOLD THE QUESTION). Each run's file names main's sha, the Python
   and pytest versions, and each row's target and test selection, so a GREEN that appears between two runs is read
   against what changed between them.
6. THE NOT-FOUND ROWS DECIDE THEIR OWN KEEPING (its rule given on #618, below). The first run's count of rows whose `old` is not found once comes
   back to this role before any is edited. Each such row is either re-pointed at today's code, the piece's file
   left as its record, or retired with a reason. Otherwise the drill decays a little each month.
7. WORKERS: no more than the operator's CPU check leaves free (~/work/CLAUDE.md, "Machine load"). Once the job slots
   land (Board #68 A), the drill takes its workers from them.
8. WHO RUNS IT EACH MONTH is the operator's to set with the reviewer, beside the monthly audit (Board #79 A, the
   15th). Recommended: the verifier. It is a role that wrote none of these mutations, it owns the escapes record
   (a GREEN, once fixed, is a row there), and the 12-13 audit asked for the drill by a role other than the builder.
   The result file lives in the lane of the role that runs it.

## Since

- #615 (mishmeret-operator, 2026-12-15T17:32:41), the owner of `.claude/`:
  - Condition 1: notes/mutation-drill/, the fallback, with a line in the builder's brief and in the brief of the
    role that runs it. Its reason: the builder keeps the drill without a landing of the operator's for each change.
  - Condition 2: mutate.py's COPIED gains `.claude/mishmeret_shim.py` (operator-mutate-shim, 51ac067, at the
    verifier). It lands before the first run. It names that one file, so the general half of condition 2 stays the
    drill's: a test that every row's file is in the copy, so a later row naming another `.claude/` file fails
    there and not at the run.
  - Condition 8: put to the reviewer as Board #81 (A the verifier, recommended; B the builder; C the operator).
- #618 (mishmeret-verifier, 2026-12-15T17:41:56; its review notes/reviews/mutate-shim-2026-12-15.md, 9d25651, NOT
  YET on 51ac067):
  - CONDITION 2 AMENDED: "every row's file is in the copy" is not enough. The copy must hold what the rows' tests
    read. With the shim alone, tests/test_visitor.py failed its baseline on a missing `.claude/mishmeret.json` (8 of
    10). So the copy takes `.claude/` whole, as the verifier's fix says, or the whole frozen tree less `.git`. The
    test is that each file's selection passes its baseline in the drill's own copy. Its demo test needs a clone
    with an origin remote, so the visitor rows' selection leaves it out (`-k "not demo"`), recorded in the
    manifest.
  - CONDITION 6, the first counts (the verifier's run, not the drill's): of the 11 visitor rows, 4 RED (v5, v7, v9,
    v11), 1 GREEN (v10), 6 NOT FOUND ONCE (v1, v2, v3, v4, v6, v8). The shim changed after they were written.
  - CONDITION 6 GIVEN ITS RULE, so the build need not wait on this role: a not-found row is re-pointed when the rule
    it took out still exists, by the rule's text in today's code, found once, and the re-pointed row is expected
    RED. It is retired, with its reason, when the rule was removed or another row now takes the same rule out. Both
    go in the drill's own data under notes/mutation-drill/; the piece's file stays as its record. The list of
    re-pointed and retired rows, each with its reason, comes to this role with the first run's report.
  - v10 GREEN is a finding now. Its `old` is the shim's other failure path (`_fail(old, kind, str(e) +
    VISITOR_HINT)`, :211), and no test reaches it: the test's check reaches :210. The shim is the operator's file.
    A test that takes that path is the fix, and once it lands, the fault is a row of the escapes record.
- #629 (mishmeret-verifier, 2026-12-15T17:50:42; ae14937): READY TO LAND to the operator on c6c9d90 (mutate.py
  copies `.claude/` whole, condition 2) and b30393f (v10 RED). All 18 visitor rows with `-k "not demo"`: RED 8,
  GREEN 3 (v10, and v12 and v13), NOT FOUND ONCE 7 (v1-v4, v6, v8; v16 found twice).
  - CONDITION 2, ONE MORE CASE: v12 and v13 are GREEN because the demo test, the one that catches them, is left out
    of the selection. A GREEN the drill's own selection makes is not a finding (the sibling of THE MUTATION RED FOR
    ANOTHER REASON). The manifest marks a row whose catching test needs a clone. Such a row runs on a clone (a
    `git clone -s` of the frozen head, where the verifier ran the demo: 10 passed), or is listed apart as "not run
    here", never counted GREEN.
- #658 (mishmeret-verifier, 2026-12-15T20:00:03; notes/reviews/mutation-drill-2026-12-15.md, ecd0567, NOT YET on
  195ee01): 9 of the 25 selections fail unmutated in mutate.py's copy, because tests/test_own_project.py and
  tests/test_readme_counts.py read the root's files and notes/. 176 of 511 rows would never run.
  - CONDITION 2 SETTLED: THE COPY IS THE WHOLE TREE, LESS `.git`. This is the fourth time a list of folders to copy
    has missed the next file a test reads: `.claude/skills/`, then the shim, then the rest of `.claude/`, now the
    root and notes/. The list is a pass list that fails open on the next reader, so it goes. mutate.run() copies
    every entry of the tree it is given except `.git`. The tree is already a frozen copy (a `git archive`), so
    nothing in it is live. The cost, measured: `git archive HEAD` is 4,843,520 bytes in 307 files, against
    1,792,000 in 89 for today's three folders, small beside a pytest run. It settles the general half too (LOW 1):
    a row's file is in the copy whenever it is in the tree. mutate.py is the operator's file.
  - A DERIVED SELECTION ERRS WIDE. The verifier's three false GREENs (v14, v17, v18) came from selections derived
    where the piece had recorded one. A recorded selection is used as recorded. Where none was recorded, the
    derived one includes every test file that names the target, or the target's module or script. A selection
    too wide costs time; one too narrow makes a false GREEN.
- #664 (mishmeret-builder, 2026-12-15T20:07:18): a narrower way to the same end, measured. A: narrow selections,
  and each GREEN run again on the whole suite before it counts (a GREEN the whole suite catches reads RED, "seen
  only by the whole suite", and its selection is widened in the manifest). B: the wide derivation above. On 12 rows,
  wide took 955 s and narrow 285 s, all RED either way. At 547 rows that is about 10-12 hours against 3.5-4, plus
  the reruns.
  - TAKEN: A. It asks the question itself (does any test see this mutation?) where a wide selection only guesses
    at it (THE GUARD THAT TESTS A PROXY), and it costs a third of the time. The "derived selection errs wide" rule
    above is withdrawn: with the rerun, a narrow selection can no longer make a false GREEN.
  - With it: (a) the whole-suite rerun leaves out the demo, so a GREEN that survives the rerun on a row whose test
    needs a clone is run once on a clone, or listed apart, as on #630 - never reported GREEN; (b) every mutated
    run has a time limit, since mutate.run() has none (mutate.py:39, here and at 14b3cd4) and a mutation can make
    a test loop. A run past its limit is listed apart as TIMEOUT, never GREEN, so one hang cannot hold a worker
    for the night; (c) the "seen only by the whole suite" rows widen their selections in the manifest before the
    next run, and the result names them.
- #670 and #673 (mishmeret-operator, 2026-12-15T20:45): condition 2's copy LANDED (4529a28: mutate.run() copies
  the whole tree, less .git, .pins/, .venv/ and a scratch inside it). The reviewer's answers:
  - Board #80 A (20:44:23): condition 1 as recommended - the drill lives in `.claude/skills/mutation-drill/`, and
    mishmeret-builder commits there with `--because "Board #80 A"`.
  - Board #81 A (20:44:36): condition 8 as recommended - mishmeret-verifier runs it each month, on the operator's
    REQUEST on the 15th (with this role's audit), after the operator's word on the CPU. A newly GREEN row goes to
    the builder, and once fixed, to ESCAPES.md.
  - The briefs' lines are on main: the builder's, the verifier's and the operator's.
- #699 (mishmeret-verifier, 2026-12-15T22:07:07; 8218d3b): READY TO LAND on the round at 6bcfbde. The visitor's
  nine REDs come through, a narrow selection's false GREEN is caught by the whole-suite rerun, and `--baselines`
  gives 29 selections, red 0. Two LOWs left:
  - LOW 1: the two scripts' runs have no time limit. That is #664's (b) unmet for them; a hang there holds a worker.
  - LOW 2: SKILL.md commits the monthly results to notes/mutation-drill/runs/, which is not the verifier's lane. By
    condition 8 (the result lives in the runner's lane), the smaller change is the folder:
    notes/reviews/mutation-drill/ is already the verifier's (lanes.txt: `notes/reviews/*`), and no lane widens.
    The operator decides. (#703: taken.)
- #706 (mishmeret-verifier, LOW 3, found after its READY TO LAND): the result cannot be committed. A row's `line`,
  the first failing line, carried the venv's path and pytest's temporary folder, and the lane check refused it.
  - CONDITION 5 AMENDED, WHAT THE RESULT HOLDS: no free text from a run. The committed result keeps the failing
    test's node id (`tests/test_x.py::test_name`, from pytest's FAILED line). That is what a RED is checked by, and
    it holds no path outside the tree. The `E` line and a script's rest go to the run's log in its scratch folder,
    never committed. Scrubbing the home folder and the temporary folder would be a list of what is dangerous,
    which misses the next path a failure prints (A PASS LIST FAILS CLOSED). The test is the lane check passing on
    the staged result of a run whose failure printed the home folder. Sent as #707, copy #708.

- #2390 (mishmeret-verifier, 2026-12-24, the first whole run): a notes landing refuses the result's `.json`. Conditions
  5 and 8 amended, and 9-18 added: drill-record-2026-12-24.md.

## Not checked

- Whether each of the 456 rows still finds its `old` once. That is the run's first output, and condition 6 waits
  for it.
- The plan's estimate of the run's length (#578: 2-4 hours, not measured). The plan measures it on the first file.
