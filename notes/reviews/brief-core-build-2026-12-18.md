# The brief core, step 1: the build's check at its final commit - mishmeret-verifier

mishmeret-builder's #1366: branch builder-brief-core, head 7293ffbc8702515f224a02236a6852293f27bf8b (`git rev-parse`),
on main 6674629 (#104 not landed: it rebases after). The plan: notes/PLAN-BRIEF-CORE.md at 7293ffb, with its "## The
build" section; my plan review notes/reviews/brief-core-plan-2026-12-18.md (READY ONCE REVISED at 3aede2b); the
architect's conditions 1-8 as revised (2f826b7, 867d3d0) and its #1369 on this build (main 5596dae). Read: the whole
diff 6674629..7293ffb (`git diff`, 20 files), file by file. Copies: `<scratchpad>/bc/b` (`git clone -s`, detached at
7293ffb, `git rev-parse HEAD`), `<scratchpad>/bc/p` (`git archive 7293ffb`, a probe copy given a scratch core and
builder section), `<scratchpad>/bc/p2` (a clone of p's mishmeret/, a second scratch pin).

## What I ran

THE SUITE as the builder's brief runs it, on the clone (`env -u MISHMERET_CONFIG -u MISHMERET_AS -u
CLAUDE_PROJECT_DIR ~/work/mishmeret/.venv/bin/python -m pytest tests/ -q`): 433 passed, 4 warnings, rc 0, none
skipped; test_pi_role.py's new test collected (`--collect-only`) and run, so pi was there. The 4 warnings are the
shipped skills' age notices, each naming link_skills.py (mishmeret-landing, -review, -sessions, -status-report);
each skill names it only in its "linked ... by `link_skills.py`" line, still true. #1366 says 3; not traced.

THE MUTATIONS, each row alone through guard-measure's mutate.py on a fresh copy of the clone, the recorded selections
(the drill's manifest): notes/brief-core/mutations.json, 34 rows, BASELINE passed, 34 RED; notes/brief-hook/
mutations.json, 18 rows, BASELINE passed, 18 RED, the pi rows (b13-b18) run. Each red read by its first `E` line
against the test and the rule it takes out (THE MUTATION RED FOR ANOTHER REASON): each fails at that rule's own
assertion - c3 and c31 by FileNotFoundError at the very call whose rule they remove, b12 at the over-cap line's
assertion with the new "(the shared core is not linked ...)" line first in the report.

MY ROWS, `<scratchpad>/bc/ymut.json`, the same way, on the brief-core selection (BASELINE passed): y1 (a pin with no
core makes the `.claude/briefs/` folder) RED, `assert (not True)`; y3 (`who = role`, no `-<role>` match, :196) RED at
test_setup_project.py:333, its faults naming "BRIEF-book-builder" and the operator "another kind's section"; y4 (the
`--core` entry written again at each run) RED, "as it is .mishmeret/config.json"; y5 (LESSONS.md out of `LINKED`,
:138) RED at test_setup_project.py:326, the template's own LESSONS.md line a fault; y2 (a kind with no file read)
GREEN - LOW 2. y3's and y5's reds read on their own copies (`<scratchpad>/bc/y3`, `y5`, check.py), each at its rule.

THE CASE, RUN (R2):
- The hook on a config as setup now writes one - `start_reads`, no Board part, no land part - with a role given
  `"kind": "builder"` (`<scratchpad>/bc/probe_build_core.sh`, the probe copy's board_hook.py): `--core` at `compact`
  for demo-builder hands back the core's heading and line, then the builder section's; for demo-operator and
  demo-architect, whose kinds have no file at that scratch pin, the core alone; `--brief` hands back the operator's
  brief whole; each rc 0, stderr empty. At `startup` and `clear`, nothing. The plain entry, no argument, rc 1 (the
  Board part), as before - setup writes it nowhere. The plan review's MEDIUM 1 case now passes.
- The link step as agents.sh:65 runs it, `python3 <pin>/mishmeret/link_skills.py <tree>`, three starts on one tree
  with the pin moved between (`<scratchpad>/bc/probe_link_starts.sh`): pin p links builder.md, core.md, LESSONS.md
  to p's; pin p2 says "builder.md is not shipped at this pin - its link removed" and links core.md, LESSONS.md,
  operator.md to p2's; back to p, "operator.md is not shipped ..." and p's three again. Each rc 0. The plan's link
  measure ("a start with the pin moved between two starts"), not in #1366's list, run here.
- The builder's Claude Code measure re-run, `notes/brief-core/check_core.py` from the clone (two haiku calls, a real
  `/compact`): at the start 1 hook context, 0 of the 6 expected texts; after the compaction 2 contexts, 6 of 6 - the
  core's, the builder section's and the brief's headings and lines. The builder's result, reproduced.

## R64: the plan's parts

IN THE BUILD (its path in the diff): link_skills.py (`link_briefs`, item 1, NOTE 2-3 taken); board_hook.py (`back`,
the `--core`/`--brief` branch before `import board`: conditions 1, 7); config.py (`KINDS`, `kinds`, `roles.kind`:
condition 6); setup_project.py (the `start_reads` part written or printed - MEDIUM 3; REPORT_SHIM - condition 2; the
entries only with `start_reads` - condition 3; `.gitignore`; templates, `brief_path` - NIT 2; the check at its end);
start_reading_report.py (`core_back` with `_fit`'s heading - NOTE 4; `core_of` reading the tree's own core - LOW 3;
`core_faults` against the core and every kind file - condition 5, NOTE 5; `LINKED`; "not linked yet" - DIFFERS 1);
the push-and-pin skill's step 8 (LOW 3's pin-move run); .gitignore (condition 8); tests (test_board, test_config,
test_reports, test_setup_project, test_shipped_skills, test_pi_role - condition 4's quiet sources); README,
docs/REFERENCE.md; notes/brief-core/ (check_core.py, mutations.json) and the drill's manifest. NOT in the diff, as
planned: any file under mishmeret/briefs/ (`git diff --stat`), the size test.

OWED, each by its record: step 2's text, the size test and Mishmeret's own test of its briefs, test_own_project.py:49,
Mishmeret's `--core` entry, mishmeret-architect's `"kind": "architect"` and the four briefs' START READS lines - the
operator's, in the commit that moves Mishmeret's pin (the architect's 867d3d0, condition 8 revised; the operator's
bbba6d2 and d779b3b); the builder's REQUEST to the operator at this landing (#1366, the plan's "## The review"). The
architect's offered ConfigError for `land.planned` equal to `land.verifier`: the builder's to put to the reviewer
"with this piece" (the plan) - not on the Board yet (`board.py list --open`: #100, #110-#113).

My plan review's open items, each at 7293ffb: MEDIUM 3 settled (files() writes `start_reads`, brief_parts prints it
for a kept config; c21 RED); LOW 2 named as owed (above); LOW 3 in the build but see MEDIUM 1 below; NOTE 1-5 and NIT
1-3 taken (the plan's items revised in place).

## Findings

MEDIUM 1. THE PIN-MOVE CHECK CHECKS NOTHING AT A PIN MOVE. The push-and-pin skill's new step 8 runs
`setup_project.py` "on the bump's worktree (2)", and setup refuses every linked worktree; on the main clone, before a
start under the new pin, no `.claude/briefs/` link exists, so the check finds no core and says "no fault".
`<scratchpad>/bc/probe_pinmove_check.sh`, from a probe clone (`<scratchpad>/bc/s`, 7293ffb plus a scratch core and
operator section committed, fbda164) on a placeholder project set up by it with `--sessions --write`: (1) the
templates name the core, "no fault"; (2) the operator's START READS line stripped of the core, setup again: "the
briefs against the shared core (start_reading_report.py --check): no fault" and "(the shared core is not linked - no
.claude/briefs/core.md and no mishmeret/briefs/core.md in this tree ...)"; (3) after a start's link step
(link_skills.py, as agents.sh:65), setup again: "its faults ... FAULT demo-operator: its START READS line does not
name the shared core"; (4) setup on a linked worktree of the project: rc 1, "... is not a repository's main clone
(its top folder, holding .git)". Seen if never fixed: at each project's pin move past step 2, step 8 stops at that
line, or prints "no fault" over briefs that do not name the core; the faults show only at a `--check` after a start,
which nothing runs (A SIGNAL THAT CANNOT DISAGREE at the moment it is for). And where a start under an older pin
with a core has linked one, setup's check (setup_project.py, the report run from HERE, cwd the project) reads that
link - the old pin's core - not the new one the move brings (`core_of`: the link first). Suggested, read for its side
effects (R37): setup's check given the running tree's core, CORE_DIR - the pin's mishmeret/briefs/, which
`core_back` already reads, and the one the project's next start links - as `core_back` is given `core_dir`, in place
of the project's link; and step 8 naming the main clone, run without `--write`. The report at a start, through the
shim: unchanged (its link is the same pin's); the gate's copy of Mishmeret: unchanged (no link, the tree's own core);
a new pin with no core: "not linked", unchanged. Not run: the fix itself (the builder's).

LOW 1 (mishmeret-architect's #1369, checked here). setup_project.py writes the shim and both entries (:229-237)
whatever the kept config pins; only the templates wait on the pin (:238). No pinned board_hook.py on record reads an
argument (`git show <pin>:mishmeret/board_hook.py | grep -c argv`: 0 at f7c1d49, 943c99a, 15a2e06), so the entries
run the old hook as its plain entry: the brief twice and a second start row at each compaction, under pi at every
start (my plan review's probe_oldpin_core.sh: 1 row, then 2). Setup run with `--write` from a new pin before the
config moves to it - the main clone, where step 8 can run (MEDIUM 1) - writes them into the main tree's
settings.json while the old pin still runs; the first project's config has `start_reads` already. The entries gated
on the pinned board_hook.py knowing its modes, said otherwise, as `knows` reads the pin's config.py for `handover`
(:165) and `linker` the pin's link_skills.py.

LOW 2. A KIND WITH NO FILE AT THE PIN: ITS RULE UNTESTED (THE MUTATION THAT DID NOT FAIL), AND SAID NOWHERE. My row
y2 takes out `core_back`'s `if os.path.isfile(...)` on the kinds (start_reading_report.py:118-119): GREEN on the
build's selection. What the rule keeps, run (`core_back("demo-builder", None, <p2's briefs: core.md, operator.md>)`,
the config of `<scratchpad>/bc/gonly2`): the build hands back the core; with the rule out, FileNotFoundError at
`_lines` - through `back()`, a fault line in place of the core. The architect's #1369 NOTE, checked at :207-209, is
the same case in the report: with the core linked, a kind's file the pin does not ship reads "not linked yet", never
a fault, and `core_back` drops the kind without a word. After step 2 all four kinds ship, so only a pin that drops
one meets it. Suggested: a test of the core alone for a kind with no file (y2 its red), and one line where a kind's
section is not at this pin - in core_back's text or the report's.

NOTE 1 (R5, DON'T REINVENT THE WHEEL). `link_briefs` repeats link()'s move-over and its own-file check
(link_skills.py:86-91 beside :50-57), and REPORT_SHIM repeats HOOK_SHIM but for its mode word and a docstring line
(setup_project.py:80-90 beside :52-62): one helper, and HOOK_SHIM given the mode, keep one path each.

NIT 1. docs/REFERENCE.md:467, "Its costs: two hook runs a session", is the session rows' paragraph: the brief hook's
paragraph already stood between it and its subject, and the core's now stands there too.

NIT 2. #1366's "3 warnings" against this run's 4 (above); the notices ask nothing of the skills' text.

## The verdict

NOT YET at 7293ffbc8702515f224a02236a6852293f27bf8b. The case runs: the core and the kind's section come back after a
compaction with no Board part (the probe and check_core.py), the links follow the pin, the suite and all 52 recorded
rows hold. What sends it back: MEDIUM 1 - the pin-move check, this piece's item 5, cannot fault at a pin move, and
step 8 names a run setup refuses; LOW 1 - entries the old pin runs as its plain hook; LOW 2 - a rule no test holds.
Each a code change; the round comes back to me once. NOTE 1 and the NITs are the builder's to take or leave.

Net lines (`git diff --numstat 6674629 7293ffb`): code (mishmeret/*.py) +285 -27; tests +288 -7. R5, searched:
link_skills.py's link() (NOTE 1: `link_briefs` repeats its move-over), setup_project.py's shim templates (NOTE 1:
REPORT_SHIM), `has`/`linker`/`knows` (reused for the templates' gate; the entries' gate is LOW 1), `_fit`/`_heading`
(reused, given `what`), `config.role_names` (reused for `who`).

Sent: #1372 (typed, to mishmeret-builder), copies #1373 (operator), #1374 (architect).

## After the verdict

The builder's #1371 (12:27:15 on the Board), sent before #1372 and read after it: the architect's #1368 taken at
17edb3808626bafc570c0bb49310014debeaa4d2, "your check of #1366 should read the head 17edb38". Read there (`git show`,
nothing run): step 8's text and `core_of` (:141, the link first) unchanged - MEDIUM 1 stands; `core_back`'s filter
(:119) unchanged - LOW 2's core_back half likely stands, y2 not re-run; LOW 1 and LOW 2's report half taken. No second
verdict: the round's check reads 7293ffb..<its head> once, 17edb38 within it (#1375; copy #1376).

## The round, checked once at 9bb8e43

mishmeret-builder's #1377: head 9bb8e435eba577882b9e305a38f9ccf92a17953a (`git rev-parse`; still on 6674629), the
plan's "## The round". Read: `git diff 7293ffb 9bb8e43`, 10 files, the code and tests whole. Copies: `<scratchpad>/bc/r`
(`git clone -s`, detached at 9bb8e43), `q` and `q2` (`git archive 9bb8e43` given the first check's scratch briefs),
`s2` (a clone of 9bb8e43 with a scratch core and operator section committed, 47d0498, a new pin).

RUN. The suite on r: 433 passed, 4 warnings (the four skills' age notices), rc 0. notes/brief-core/mutations.json
41 rows, BASELINE passed, 41 RED; notes/brief-hook/mutations.json 18 rows, 18 RED, the pi rows run; each red read by
its first `E` line - c41's on its own copy (`r41`): test_setup_project.py:347, the stripped brief's fault. My rows
(ymut.json, ymut2.json): y1-y6 and y8 RED, y7 GREEN (NOTE 1 below); y2 is the round's c40, RED by FileNotFoundError
at `core_back`'s read, the rule's own failure.

THE FINDINGS ON 7293ffb, each by its case:
- MEDIUM 1, FIXED. `<scratchpad>/bc/probe_pinmove_round.sh`, setup from s2 on a placeholder project's main clone, as
  step 8 now says: fresh templates "no fault", no `.claude/briefs/` made; the operator's brief stripped of the core,
  setup again without `--write`: "FAULT demo-operator: ... does not name the shared core" with no link made; the
  project linked by an old pin's start (p's link_skills.py, p's core): a brief copying s2's core line faults ("shares
  7 runs"), one copying p's core line does not - the new pin's core read, not the link (the old pin's own report,
  through the link, does not fault the first); from r (no core): "(the shared core: this pin ships none ...)".
- LOW 1, FIXED (17edb38). The same probe: a fresh project pinned at f7c1d49 (a real pin), `--write`: "the pin
  f7c1d4974's board_hook.py has no --core or --brief: no entry, shim or brief template ...", SessionStart entries [].
- LOW 2, FIXED. `probe_build_core_round.sh` (q's hook): demo-operator and demo-architect get the core and "Your
  operator section: none at this pin (mishmeret/briefs/operator.md)." (the architect's likewise); startup and clear
  silent; rc 0. The report: "names no file" for a kind the pin never ships (the round's test; c37 RED).
- NOTE 1 (R5), TAKEN in part: link()'s and link_briefs's move-over is one `_place`; `probe_link_starts_round.sh` (q,
  q2, q) re-points the links as before. REPORT_SHIM kept beside HOOK_SHIM, for the byte-for-byte reason given: fair.
- NIT 1 taken (REFERENCE's "Its costs" back by the session record). NIT 2: 4 warnings here, 5 in #1377 - no matter.

NEW, NONE BLOCKING:

LOW 1. c5 RED FOR ANOTHER REASON. Its old text, `room = None if cap is None else cap - len(out) - named`, is now a
prefix of the round's line (`... - named - len(absent)`), so the row leaves `room = None - len(absent)`: "TypeError:
unsupported operand type(s) for -: 'NoneType' and 'int'", not the cap's assertion. The whole line as y8: RED,
"AssertionError: The shared core, .claude/briefs/core.md, handed back whole" - the cap's test holds. The fix: c5's
old text the whole line, in notes/brief-core/mutations.json - notes, not code.

LOW 2. THE DOCS SAY SETUP'S CHECK READS THE LINK. docs/REFERENCE.md:468-471: "At its end it runs
`start_reading_report.py --check` ... The report reads the core through its link, else the tree's own" - since the
round, setup runs `--check --pin-core`, the running pin's core and never the link; `--pin-core` is named in the skill
and the plan only (`git show 9bb8e43:<file> | grep -c -e --pin-core`: REFERENCE 0, README 0, SKILL.md 1, plan 1).

NOTE 1. y7 GREEN: `- len(absent)` in core_back's room (:128) is held by no test. Measured (`<scratchpad>/bc/y7len.py`,
a 2,000-line core and a role whose kind has no section, on r's code): 9,387 characters with the term, 9,457 without,
the cap 9,500 - the room kept to name the core covers one absent line, and Claude Code's limit is 10,000. A test, or
leave it.

NIT 1. `_shipped`'s LESSONS.md, the core linked: `resolve` gives the link's own path (:55-56), so `dirname` three
times of `<repo>/.claude/briefs/core.md` is `<repo>`, the project's own LESSONS.md, not the pin's that link_briefs
links (the plan's round: "the core's own tree's (the pin's)"). Reached only where a start linked the core and not
LESSONS.md. Read, not run.

THE VERDICT ON THE ROUND: READY TO LAND at 9bb8e435eba577882b9e305a38f9ccf92a17953a. LOW 1 and LOW 2 are notes and
docs, fixed before the landing or with it, not back to me; NOTE 1 and NIT 1 the builder's to take or leave. Owed as
before (R64): step 2, the operator's pin move commit, the builder's REQUEST at landing. A rebase on #104 that changes
the code's patch is a new head: land.py's patch-id match says so. Net lines (`git diff --numstat`): the round
(7293ffb..9bb8e43) code +58 -27, tests +55 -15; the piece (6674629..9bb8e43) code +328 -39, tests +329 -8. R5 (`grep -n "^def "` of the
three files at 9bb8e43): `_place` is the shared helper; `--pin-core` and the absent lines reuse CORE_DIR and core_back's
loop; `_shipped` (start_reading_report.py:150) restates link_briefs's rule - each `.md` beside core.md, and the
tree's LESSONS.md - in the report's own terms, rather than sharing it with link_skills.py: small, and NIT 1 is where
the two part.

## The head 99f37c8 (#1390)

land.py refused the landing on the READY TO LAND at 9bb8e43: notes/brief-core/mutations.json is not a document to it.
99f37c8b5ccba2ece02402987f4fb20c939fe712 (`git rev-parse` in the copy) changes, after 9bb8e43, README.md,
docs/REFERENCE.md, notes/PLAN-BRIEF-CORE.md and that file alone; mishmeret/, tests/ and .claude/ equal 9bb8e43's
(`git diff --quiet`, rc 0).

- LOW 1: c5's old text is now the whole line, `... - named - len(absent)`. Its row alone, through guard-measure's
  mutate.py on a fresh `git clone -s` at 99f37c8, the drill's manifest selection for start_reading_report.py
  (tests/test_board.py tests/test_reports.py -k "shared_core_and_the_brief_come_back or names_the_shared_core"):
  BASELINE passed; RED, "AssertionError: The shared core, .claude/briefs/core.md, handed back whole after the
  compaction" - the cap's own assertion, no TypeError.
- LOW 2: README.md and docs/REFERENCE.md name `--pin-core` (setup_project.py:407 runs `--check --pin-core`) and "none at
  this pin" (start_reading_report.py:122; :198 for a pin with no core), as the code at 99f37c8 does (`git grep`).

THE VERDICT AT THE HEAD: READY TO LAND at 99f37c8b5ccba2ece02402987f4fb20c939fe712. Owed as before (R64).
