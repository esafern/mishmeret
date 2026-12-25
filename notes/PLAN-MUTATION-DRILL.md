# The mutation drill: every stored mutation again on main's head, kept (#576, #587)

The reviewer's word through mishmeret-operator (#576, 2026-12-15 15:00): every stored mutation is run again on one
head of main. #587: kept as a DRILL (notes/design/test-audit-leftovers-2026-12-15.md section 4, condition 4). Its
turn (#581, #584): beside the Norm fix's check. Branch: its own, from main, after the Norm fix's build.

## The case

`git ls-files 'notes/*mutations*'`: 27 files at the plan - 25 JSON (`[name, old, new, file?]` rows, run by
.claude/skills/guard-measure/mutate.py) and two scripts (notes/check-wrapper/mutations.sh,
notes/review-skill/mutations.sh), each from a landed piece, each RED when it landed. Nothing has run them since. A
row now GREEN is a test that no longer sees its rule. A JSON file records neither its default target (mutate.py's
FILE) nor the tests its piece ran it with: each piece gave them on the command line, in its plan or log.

## The build

1. A MANIFEST, `notes/mutation-drill/manifest.json`, one entry per JSON file: its default target and its pytest
   selection, each copied from the piece's own record (the plan or log line that ran mutate.py, named in the entry).
   Where a piece recorded none, the test files that name the target, marked `derived`. A wider selection can turn
   no RED into GREEN; it costs time only.
2. THE RUNNER, `notes/mutation-drill/drill.py`: on a frozen copy of main's head (`git archive`, never a tree being
   edited), every JSON row through mutate.py's own `run()` (imported, not copied), each file's selection run once
   unmutated first; the two scripts run as they are, their `rc=` lines read (1 RED, 0 GREEN, `NOT APPLIED` not
   found, else EXIT). N workers (default 3), each its own scratch; the CPU check is the operator's rule, before it.
   A row whose `old` is not found exactly once is listed apart, not run.
3. THE RESULT, `notes/reviews/mutation-drill/<date>-<main's short sha>.json`, committed: each row's file, name and
   result. The run compares itself with the newest earlier result and prints: rows run, RED, GREEN (file and row),
   not found (apart), EXIT, faults; then what changed since the last run (newly GREEN, newly not found, rows added
   or gone).
   (Since notes/PLAN-DRILL-RECORD.md: a `.md`, all of it in one document, with no row's target and selection.)
4. THE REPORT to mishmeret-architect and mishmeret-operator, those counts copied from the output. A GREEN is a
   finding; once fixed, a row of notes/reviews/ESCAPES.md (the verifier's record, condition 1).

## The tests (tests/test_mutation_drill.py)

A placeholder tree with one rule and its test: a RED row, a GREEN row, a row whose `old` is not found, a script row;
the result file's rows; the comparison with an earlier result (a newly GREEN row named). Each shown red with its rule
taken out.

## The design's conditions (mishmeret-architect's #611, #619; notes/design/mutation-drill-2026-12-15.md, cc83b19)

TO BE MET AT THE BUILD, the plan above read with them:
1. The place: Board #80 (the reviewer's): a skill, .claude/skills/mutation-drill/, or notes/mutation-drill/ with a
   line in the builder's brief and the runner's (the operator's #616 keeps notes/ until the answer).
2. AMENDED (#619): the copy holds what each row's tests read - `.claude/` whole (the verifier's fix to mutate.py,
   the operator's, 51ac067 at the verifier, #614) or the frozen tree less `.git`. Its test: each file's selection
   passes its baseline in the drill's copy. The visitor rows' selection is `-k "not demo"` (the demo test needs a
   clone with an origin), in the manifest. AND (#630): a GREEN made by the drill's own selection is no finding -
   the manifest marks a row whose catching test needs a clone; it runs on a `git clone -s` of the frozen head (the
   verifier ran the demo there: 10 passed), or is listed apart as "not run here", never counted GREEN (v12, v13).
3. The two scripts always get the frozen copy as TREE: bare, they default to the builder's live worktree.
4. The manifest is an enumeration with a test: every notes/*/mutations* file has an entry, every entry's file exists.
5. Each result names main's sha, the Python and pytest versions, and each row's target and selection.
6. A not-found row is RE-POINTED when its rule still exists (by the rule's text today, found once, expected RED), or
   RETIRED with its reason when the rule was removed or another row takes it out. Both in the drill's own data; the
   piece's file stays as its record. The list, each with its reason, goes to the architect with the first report.
   Known now (the operator's #622, mutate.py at c6c9d90, `tests/test_visitor.py -k "not demo"`): BASELINE passed;
   RED v5 v7 v9 v11 v14 v15 v17 v18; GREEN v10 v12 v13 (v12, v13 demo rows, their test left out); NOT FOUND ONCE
   v1-v4 v6 v8 v16. To read at the build. v10 RED since the operator's b30393f (#630).
7. Workers under the CPU check, then the job slots.
8. Who runs it each month: Board #81 (the reviewer's).

## BUILT

- drill.py (notes/mutation-drill/ at the build; .claude/skills/mutation-drill/ since the round, Board #80 A): `drill.py
  FROZEN RUNS SCRATCH [--workers N] [--only FILE ...]`, FROZEN a `git clone
  -s` of main's head. Each JSON row through FROZEN's guard-measure mutate.py `run()`, as landed (37e5567: `.claude/`
  whole), with `-q -x` after the row's selection; each selection run unmutated once first, a red one listing its
  rows apart; a row not found once, marked not run here, or retired is listed apart, never GREEN. Scripts get FROZEN
  as TREE (condition 3), their own `name: rc=N` lines read. overrides.json re-points or retires (condition 6; none
  yet). The result RUNS/<date>-<sha7>.json names main, Python, pytest, each row's target and selection
  (condition 5); the report compares it with the newest earlier one.
- manifest.json, beside drill.py: 29 entries - every tracked notes/*mutations* file and the drill's own. Each
  JSON file's default target DERIVED (where its bare rows' `old` is found once today: unanimous in each file that
  has any), each target's selection the tests importing it or naming its file, its own test file first; recorded
  where a piece recorded one (downloads: `tests/test_guard.py -k hand_over`); keepalive_due.py's and
  test_readme_counts.py's by hand. The demo's run deselected wherever tests/test_visitor.py is selected (it needs a
  clone); visitor's v12, v13 not run here (#630).
- tests/test_mutation_drill.py: the drill on a placeholder tree (RED, GREEN, not found, not run here, re-pointed,
  retired, a red selection, a script with its TREE, the comparison) and condition 4's enumeration. 2 passed.
- The drill's own rows, notes/mutation-drill/mutations.json: 10, all RED - run with notes/ copied, since mutate.py
  copied no notes/ (then in the manifest as not run here; since the round, run).
- TIMED on a frozen clone of main fb37632, watch-ring and binary-f (12 rows), 3 workers: the first selections (every
  test naming the module's bare name) 955 s; with `-x` alone 709 s for 5 rows; the narrowed selections 285 s for
  12, all RED. So about 24 s a row. At 943c99a, 28 files, 26 JSON, 531 rows (the verifier's NIT 1, #656: the
  plan had said 27 and 456); with the drill's own, 29, 27 and 547 - about 3.5-4 hours, role_guard's rows the
  slowest (test_guard.py), plus a whole-suite run for each GREEN under its selection.
- The Norm fix's mutations file (landed 943c99a): its entry added at the rebase, recorded from its own run (both
  targets, tests/test_setup_project.py) - the enumeration test red without it, as condition 4 meant. The first
  run waits for this to land (FROZEN must hold the manifest).

## The round (mishmeret-verifier's NOT YET on 195ee01, #656; the architect's #659, #665)

- HIGH 1, the copy: 9 of 25 selections failed unmutated (tests/test_own_project.py reads notes/ and the root's
  agents.sh, tests/test_readme_counts.py README.md), 176 rows never run. Settled by the architect (#659): mutate.run()
  copies the tree whole less `.git` - the operator's change, 14b3cd4 (#662); the drill calls run() plainly and
  WAITS FOR IT TO LAND. A snapshot of the tree less `.git` ran the whole suite: 385 passed, the one failure the
  manifest's own test (it needs git; #656 LOW 2 made it fail there) - with the demo, drill.py's CLONE.
- HIGH 1, the selections: the visitor's recorded one (`tests/test_visitor.py -k "not demo"`, #619, #622) for every
  target. Derived ones stay narrow - the architect's A (#665), its #659 point 2 withdrawn: a row GREEN under its
  selection runs again on the whole suite less CLONE, then CLONE's tests on a `git clone -s` of FROZEN with the
  mutant committed; one either sees is RED, `wide`, listed "widen their selections in the manifest before the next
  run" (#665 (a), (c)). A selection red unmutated fails the run; `--baselines` runs each selection, the whole suite
  and the clone's tests unmutated and says each (condition 2's check).
- #665 (b): every pytest run under LIMIT (1,200 s; mutate.run() has none, so the drill gives its `subprocess` one);
  past it, TIMEOUT, failing the run, never GREEN.
- LOW 1: a row's exception (a file outside the copy) is FAULT, and the run goes on. LOW 2: the manifest test reads
  `git ls-files`' exit and refuses an empty list. NIT 1: the counts above.
- The verifier's NOTE 2 (#667): config.py's selection failed unmutated by an order dependence on main since 67aa5cc -
  tests/test_setup_project.py loads a checkout's setup_project.py, which leaves the checkout's link_skills in
  sys.modules for test_shipped_skills.py's link test. The test now puts sys.path and sys.modules back. Its case
  (`pytest tests/test_setup_project.py tests/test_shipped_skills.py::test_every_shipped_skill_names_...`): rc 1
  before, 5 passed after.
- Board #80 A (the reviewer's): the drill is a skill - .claude/skills/mutation-drill/, its SKILL.md the steps
  (the CPU, a frozen clone, the baselines, the run, each line read, the report); drill.py and manifest.json moved
  there. The drill's own rows and the dated results stay in notes/mutation-drill/ (records). Board #81 (who runs it)
  is open.
- AT THE ROUND, on a `git clone -s` of 406d439 with the operator's mutate.py (14b3cd4) in place: the visitor file
  through the drill - rows 18: RED 9 (v5 v7 v9 v10 v11 v14 v15 v17 v18, the verifier's nine), GREEN 0, apart 9 (7
  not found once, v12 v13 not run here). `--baselines` over the whole manifest: 29 selections (the whole suite and
  the clone's among them), red 1 - config.py's, NOTE 2's order dependence; at 73d1f33 (its fix) its three files'
  selections: 6, red 0.
- AT THE ROUND'S HEAD (rebased on main 43c2b5c, mutate.py 4529a28's): the drill's own 19 rows through main's
  mutate.py on a `git clone -s`, the placeholder test's selection: BASELINE passed, 19 RED. The suite, serial: 387
  passed.
- The drill's own rows run now (notes/ is copied): their selection leaves out the manifest's test. d1-d20, 19 rows
  (d11 dropped with the mutate.py change it named).

## At READY TO LAND (#697), left for a follow-up (not blocking)

- LOW 1 (round): `run_script` runs the two scripts with no time limit, and their own pytest calls have none - the
  docstring's "Every pytest run has LIMIT" is not true of them. One looping mutation of their 21 rows would hold the
  monthly run.
- LOW 2 (round), FIXED by the operator (#700, #717): SKILL.md step 4 and THE RESULT name notes/reviews/mutation-drill/,
  the verifier's lane already (it runs the drill, Board #81 A; condition 8: the result in the runner's lane).
- NOTE 1: the whole-suite rerun stops at the first failure, so a flaky test can show "only the whole suite sees it";
  the listing names the test.
- check.py's mutations (notes/check-eperm/, on builder-check-eperm) gain their manifest entry when that lands after.
  Done on that branch (cdbd53f), and the cross-send's on its (3d68319): at the verifier, #719.

## The follow-up (builder-drill-followup): LOW 1, and LOW 3 (#705) the architect's way (#707)

- LOW 3, the case: the verifier's result of the round (row v5) carried the venv's path and pytest's temporary folder,
  named for the login, in its `line`; the lane check refused it. A row's `line` was a failure's first `E ` line, an
  exception's words or a script's rest - free text, any path a failure prints.
- The fix keeps what the result's readers need, the failing test's node id (`tests/test_x.py::test_name`), from a
  JUnit report each run writes in its scratch (`--junitxml`; mutate.run() unchanged, it is the operator's): no path
  outside the tree, the same from run to run. A FAULT keeps its exception's type name; a TIMEOUT `past N s`; a script
  row its name, result and `NOT APPLIED`/`DOES NOT PARSE` alone. The free text goes to SCRATCH/said.txt, read there,
  never committed; main() prints its path. A pass list, not a scrubber (#707).
- LOW 1: a script entry runs in its own process group under SCRIPT_LIMIT (3 x LIMIT, an hour), the group killed past
  it (EPERM from an exiting group taken as gone, #687's lesson), a TIMEOUT row.
- Tests (tests/test_mutation_drill.py, the first test): a1's failure prints the home folder; the result's rows carry
  node ids (a1, and a2's "only the whole suite sees it: tests/test_g.py::test_g"), a8's FAULT `FileNotFoundError`; no
  line of the written result matches lane_check.py's own scan (`forbidden()` and its address check, loaded from the
  tree), and said.txt holds the home folder. A script whose child outlives SCRIPT_LIMIT=1: TIMEOUT, the child killed.
- Mutations: d21-d27 in notes/mutation-drill/mutations.json; d15 re-pointed at its line's new text. All 26 rows (d1-d27
  less d11) through main's mutate.py, `tests/test_mutation_drill.py -k runs_each_row -q -x`: BASELINE passed, 26 RED.
  The suite serial: 388 passed.
- The round (the verifier's #767, its probes x1, x2 GREEN): LOW 1, the test's script prints the home folder after
  `rc=1`, as check-wrapper's does; LOW 2, a passing test before the failing one in the test's file, as a real `-x`
  report lists it. d28, d29 (the probes as rows): BASELINE passed, 2 RED. The suite not run again: low resource mode
  (#765); the change is the test's own placeholder files.
- NOTE 1 stays as said.

## Asked

- The runner in `notes/mutation-drill/` (the builder's lane), not in .claude/skills/guard-measure/ (the operator's):
  it is Mishmeret's own drill, not shipped. The verifier's or the architect's word if another place is meant.
- Its length is measured on the first file and sent before the rest (#578: 2-4 hours, not measured).
