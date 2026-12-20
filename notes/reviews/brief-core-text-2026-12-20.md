# The brief core, step 2 (its text): the check at its final commit - mishmeret-verifier

mishmeret-operator's #1531: branch operator-brief-core, head eeb54c15286a9596d6ffc8d65f1d84e126a168c1 (`git
rev-parse`), one commit on main f843f71 (`git merge-base --is-ancestor`). The plan: notes/design/brief-core-plan-
2026-12-18.md, step 2 and its "Since" section. Read: the whole diff f843f71..eeb54c1 (8 files), file by file; the four
Mishmeret briefs at eeb54c1 (each RULES KEPT block, SENDING, the corner and state lines, the interview rule); #1395
and #1417 on the Board's record. Not read: Girsa's roles/LANES.md (the source of A MESSAGE); brief-drift's core.py not
run again. Copies (`git clone`, detached at eeb54c1, `git rev-parse HEAD`): `<scratchpad>/c2/s` (the suite), `m` and
`m2` (the mutations), `p` (probes).

## What I ran

- THE SUITE as the builder's brief runs it, on `s`: 462 passed, 13 warnings in 356.07s, rc 0, none skipped - the
  operator's count. The warnings: the shipped skills' age notices and fork's DeprecationWarning, as on main.
- THE LANE CHECK, from the main clone (its roster): `MISHMERET_COMMIT_MESSAGE=<git log --format=%B of the range>
  lane_check.py mishmeret-operator --range f843f71..eeb54c1` (through check.py): 8 paths, PASS, rc 0.
- THE MUTATIONS, through the drill (`drill.py --only`, the manifest's selections, the baselines first), on `m`:
  notes/brief-core/mutations.json and notes/brief-hook/mutations.json, "rows 59: RED 59, GREEN 0, apart 0", the pi rows
  (b13-b18) run. Each red read by its failing test (the result's node ids) and its first `E` line (said.txt): each at
  its own rule's test. On `m2`, notes/miss-rows/mutations.json, since the change moves `_miss_project`'s core:
  "rows 58: RED 58, GREEN 0, apart 0"; the core's rows m55-m57 RED at
  test_the_rule_list_is_read_from_the_files_at_each_call, the test that builds its own core (test_board.py:2872).
- THE OPERATOR'S REDS, each on its own copy of `p` (`<scratchpad>/c2/reds.sh`): the core padded by 2,500 characters,
  3 failed at test_shipped_core.py:29 (operator.md, verifier.md, operator.md not whole); verifier.md removed, 3
  failed - the listing test at :18 and the two verifier cases by FileNotFoundError at :28. Mine: padded by 200, and
  by 150, each fails [kinds4] (the operator with the verifier) alone, at :29.
- THE CASE, RUN (`<scratchpad>/c2/case.py`): the copy's board_hook.py `--core` at a compaction, on the copy's own
  config, for each Mishmeret role, under Claude Code and with a pi runner named: rc 0, no stderr; the operator 7,008
  characters, the verifier 7,269, the builder 6,624 - each the core and its kind's section whole, no other section;
  the architect 4,959, the core alone ("kind": "architect" is the pin move's). Nothing on the scratch Board. Real pi
  with the shipped core: not run (test_pi_role's run uses a placeholder core).
- THE SOURCES: each clause of the four RULES KEPT blocks and the SENDING paragraph is in core.md (check.py's path left
  to the project, as design item 1 says); the corner lines word for word; #1417's line in core.md's MISSES with its
  verifier and operator parts in their sections; the interview rule in builder.md and architect.md equal to the two
  briefs' text less its source note. Shared 8-word runs with the shipped skills and LESSONS.md
  (`<scratchpad>/c2/runs8.py`): 5, 5, 1 and 4 - no second copy of a skill's rule.
- The flags and keys the text names, read at eeb54c1: board.py's `miss --of --reviewers --at`, `misses`, `facts`,
  `ask`, `--for`, `waiting-reviewer`; land.py's `--plan`; config's `sizes.state_limit`; lane_check.py's
  MISHMERET_COMMIT_MESSAGE and `--range`. Each there.
- The interim, landed before the pin move: start_reading_report.py runs only by hand, from setup_project.py:422 and
  the push-and-pin skill (`git grep`), so no start reports Mishmeret's untrimmed briefs against main's new core.

THE OPERATOR'S QUESTION (#1531): c3 (no core, not said) is RED at test_board.py:3451, `assert '' == 'No shared
co...more to read.'` - the core_back call on an empty folder; the hook run's old assertion is gone. board_hook.py
passes core_back's text through unchanged (:43-45), so no branch of the hook is left unseen. c2 is RED at the new
heading assertion.

## Findings

MEDIUM 1 - a project setup_project.py makes is handed a core written for the Board and land.py it lacks. setup
writes a brief template naming the core only where the pin has core.md (setup_project.py:262), and the `--core`
SessionStart entry where the pin's hook knows the mode; it never writes a Board or land part (the demo adds both by
hand, demo.py:118-122). Run on a placeholder project (`setup_project.py <proj> --project demo --operator
demo-operator --role demo-builder=<wt> --commit ...`): at f843f71, "the pin f843f71cb has no shared core ... no brief
template is written"; at eeb54c1, notes/BRIEF-demo-operator.md and -builder.md, START READS naming
.claude/briefs/core.md (and operator.md), and a config with neither part. eeb54c1's hook `--core` on that config
(`<scratchpad>/c2/ga_case.py`): the core whole to both roles, `land.py commit` and `board.py inbox` in it; f843f71's
hook, "No shared core at this pin". eeb54c1's role_guard.py on it (`ga_guard.py`, the role on argv): a plain `git
commit` in the builder's worktree rc 0, the operator's `git commit` and `git merge demo-builder` in the main clone rc
0, a push rc 2 [push]. So core.md:36's "the guard refuses a plain `git commit` in a role's tree" and operator.md:4's
"the guard refuses a landing `git merge` there" are false there, as docs/REFERENCE.md:144-145 says ("With no landing
part, `git commit` and a landing `git merge` run as git makes them - there is no `land.py`"). Seen if never fixed:
after the next push, a user who takes the guard alone as the README and TUTORIAL.md:71-76 give it has roles told at
every start and every compaction to run a board.py and a land.py their project does not have. Two fixes, the owner's to
choose (design item 5 is the architect's): setup writes no template and no `--core` entry, and says why, where the
config has no land or Board part, as it does for a pin with no core (setup_project.py, the builder's); or core.md says
which rules hold only with the Board and land.py (the operator's text, within NOTE 1's 61 characters or with a cut).

NOTE 1 - the core's headroom is 61 characters, not 182. Measured (`<scratchpad>/c2/headroom.py`, core_back as the
test calls it): the operator with the verifier takes 9,318 of 9,500 and fails past 61 more; one kind alone, 2,110
(verifier) to 2,757 (builder). core_back keeps room to name each part still to come (start_reading_report.py:122).
Seen: the next core change over 61 characters - MEDIUM 1's text fix, or step 4's REQUEST bringing Girsa's rules -
fails test_shipped_core [kinds4] until something is cut.

NOTE 2 - six of the core's nine paragraph heads are `--rule` keys. board.py's brief_heads takes a head only with ":"
after it (board.py:782): YOUR CORNER, A MESSAGE and YOUR STATE are not keys, nor operator.md's THE MAIN CLONE, THE
PUSH, THE PIN, nor builder.md's A PIECE. MISSES says `BRIEF <HEAD>` "of the missing role's brief", while miss_rules
takes the core's and its kinds' heads too (board.py:813-814). Mishmeret's briefs have the same forms today; no miss
row is on the record (`board.py misses --days 365`). Seen: a missed corner, message or state rule is written `--rule
none`, or refused with the nearest keys.

NIT 1 - verifier.md's `cp -c -R` is macOS's clone (EVERY PLATFORM IT WILL RUN ON), and "R1-R64" goes stale at the
skill's next rule; operator.md:4-6 gives `.claude/` to the operator as every project's rule, where each project's
lanes decide (Mishmeret's .claude/lanes.txt:3; Girsa's and Norm's not read).

## The plan's parts (R64)

- In the build: core.md and the four sections (design item 1), the size test (the "Since" section), the four step 1
  tests no longer pinned to an absent core.
- Owed, by record: the four briefs trimmed and their START READS lines; settings.json's `--core` entry and "kind":
  "architect"; the briefs' copy-check test and test_own_project.py:49; the step's measure, each brief's bytes and the
  copy check at 0 (#1395's REQUESTS 1-3; #1531's "not in this commit") - the own pin move, checked there. #1417's
  line reaches the roles with those START READS lines.
- Steps 3-4: Norm's and Girsa's, at their pin moves.

## The verdict

NOT YET, on MEDIUM 1: landed, it turns on a core that is wrong for the guard-alone project the README offers, at the
next push. NOTE 1-2 and NIT 1 block nothing. A round on MEDIUM 1 comes back to me once. Net lines: 150 of text, 35
of tests added and 3 removed. R5: the test reads the shipped files through core_back and config.KINDS, as the step 1
tests read scratch cores (test_board.py:2872, :2934; test_reports.py:234); nothing new beside them.

## The round at 9f38777 (#1556)

The round: operator-brief-core at 9f38777c2f24105f23cd0af8e6b1cecae6ace819, two commits (988698c, then 9f38777) on
main e255a08. e255a08 is the builder's gate, landed on my READY TO LAND #1552; its code commit 62fce4a carries
9efbcd7's patch-id. The copies (`<scratchpad>/c6`):
- clones at 9f38777: `s`, `d1`, `d2`, `m`, `x`
- a clone at e255a08: `g`
- `p`: `git archive 9f38777 mishmeret LESSONS.md`

### What I ran

- THE REBASE, read by patch-id (`git diff <c>^ <c> -- <path> | git patch-id --stable`):
  - mishmeret/briefs/, tests/test_shipped_core.py and tests/test_pi_role.py are the same in eeb54c1 and 988698c.
  - 9f38777's patch-id is 0db9b6a's.
  - tests/test_board.py is the conflict. _miss_project's CORE_DIR line is as before. The hook run's `--core`
    assertion is now the builder's: the gate's line, in a project with no Board part. Its docstring is reworded.
- THE SUITE, the builder's brief's command on `s`: "463 passed, 13 warnings in 401.21s", rc 0. That is the operator's
  count.
- THE LANE CHECK over e255a08..9f38777 for mishmeret-operator, with the range's messages in MISHMERET_COMMIT_MESSAGE: 8
  paths, PASS.
- MEDIUM 1'S CASE, again (`c6/case.py`, rc 0). Setup came from the clone `m`, whose tree ships the core, run with
  `--commit 9f38777 --sessions --write`. It said "the config lacks the parts the shared core needs (board, landing):
  no `--core` entry and no brief template are written". It wrote no notes/ and only the `--brief` entry. The readers
  of pin `p`:
  - the linker made no .claude/briefs/;
  - the check, plain and `--pin-core`, rc 0, gave the parts' line;
  - the hook's `--core` for ga-operator and ga-builder gave "No shared core for this project: its config lacks the
    board, landing parts ...", and with start_reads taken out, the three parts.
  The real configs, read only, through `p`'s hook:
  - Mishmeret's operator: 6,973 characters, the core and the operator section whole.
  - Mishmeret's verifier: 7,205 characters, with the verifier section.
  - Mishmeret's builder: 6,564 characters, with the builder section.
  - Mishmeret's architect: 4,899 characters, the core alone. Its `"kind": "architect"` is the pin move's.
  - Girsa's operator: 6,973 characters.
  - Norm's operator: the gate's line, "lacks the landing, start_reads parts".
  MEDIUM 1 is fixed.
- THE HEADROOM (keep's `c2/headroom.py` on `x`):
  - operator: 2,406 characters of headroom
  - verifier: 2,174
  - builder: 2,817
  - architect: 2,706
  - operator with verifier: 100, out 9,279 of 9,500. That is the operator's count; NOTE 1's 61 is now 100.
- THE ROUND'S NOTES, read against their sources:
  - verifier.md's clone and R<n> answer NIT 1.
  - core.md's YOUR STATE reads "within `sizes.state_limit` where the config sets one" (the architect's note).
  - operator.md's settings sentence is now "Where the project's lanes give you its settings". In Mishmeret,
    .claude/lanes.txt:3 gives `.claude/` to the operator.
  - The new push sentence is the operator brief's own rule (notes/BRIEF-mishmeret-operator.md:82-83, norm-operator's
    #1530), to come out of the brief at the pin move's copy check.
  - The cut parentheticals ("with tail, head or grep", "by rule, role and catcher") drop no rule.
- WITH THE GATE'S ROUND: 047b31b applied on 9f38777 in `x` (`git cherry-pick -n`). The six test files either touches
  passed: test_shipped_skills, test_shipped_core, test_reports, test_setup_project, test_pi_role and test_board, 102
  passed.
- THE DRILL'S ROWS on the touched code, at 9f38777 (`d1`, 2 workers: brief-core and brief-hook; `d2`: miss-rows):
  - brief-core and brief-hook: 60 rows, RED 52, GREEN 4 (c2, c26, c29, c41), apart 3 (c23, c31, c38).
  - The drill's whole-suite baseline failed unmutated on test_guard.py's every-tool test ("ArtifactComments"), under
    a load low resource mode was then called for (#1560). The suite on `s` passes that test.
  - miss-rows: 58 rows, RED 57, apart 1 (m55).
  - The four GREENs re-run over six whole test files (mutate.py on `x`): c2 RED, at the gate's walk test. c26, c29
    and c41 stayed GREEN; GREEN again over every test file that runs setup but test_visitor.py. That file needs a
    repository, and it reads no brief line (:240).
  - The same rows at e255a08, the gate alone (`g`, 1 worker): c26, c29 and c41 GREEN; c23, c31, c38 and m55 apart; c2
    seen only by the whole suite (test_pi_role.py's compaction test).
  - At eeb54c1 all were RED (V359). So these are the gate's, not this round's. They go to the builder, in
    notes/reviews/brief-core-gate-build-2026-12-20.md, "After the landing".

### The verdict on the round

READY TO LAND at 9f38777c2f24105f23cd0af8e6b1cecae6ace819: MEDIUM 1 fixed by the gate, and the round's notes read. No
new finding is this round's. Owed, unchanged: the own pin move (#1395's REQUESTS 1-3), checked there.
