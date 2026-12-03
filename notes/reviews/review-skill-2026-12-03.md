# The shipped review procedure, mishmeret-review (notes/PLAN-REVIEW-SKILL.md): the plan's review

mishmeret-verifier, 2026-12-03 13:07. One round, on Board message #29 and the builder's addendum (the measure scripts
moved onto the branch).
- **What was reviewed:** the plan at `builder-review-procedure` f8094ba: efe3b4d plus the measure scripts in
  `notes/review-skill/`. The tip 13a3a0b adds only the builder's state and log.
- **The prototype:** the uncommitted diff in the builder's worktree, its `git diff` sha1 308944872e58, and the
  untracked `mishmeret/skills/mishmeret-review/SKILL.md`, sha1 10efc77d1a38, 183 lines. Both were the same at the
  first read and at 13:07.
- **The design:** mishmeret-architect's notes/design/review-skill-2026-12-03.md (b3f59dc; its count corrected to 11
  at 5c2596d), and girsa-verifier's read of the mapping (message #28; its READ.md in the first project's tree).

**Verdict: READY ONCE REVISED.** MEDIUM 1, LOW 1, NOTE 1, NIT 1-2.

## Does the case occur?

Yes. Re-run read-only on the first project's record, before any code was read:
- **Its `/review`** at ed059eae0: 101 lines (`wc -l`). Lines 11-13 hold "Until it ships, the general rules stay in
  `roles/girsa-verifier.md` (WHAT IS YOURS, LEARNT); then they move there". Both files are the same at the first
  project's main 0bcd8cf6f (`git diff --stat` empty).
- **Its verifier's role file** at ed059eae0: 7 WHAT IS YOURS bullets, and 53 LEARNT lines (`grep -c '^- ('` over the
  section). The section's header lists the 19 groups moved to `/review`.
- **#346**, in the first project's `board.jsonl`: answered A at 2026-11-30T12:44:11. Its AFTER A: "The citation
  normalizer gets the general half once its starts carry the shipped skills."
- **The normalizer's config** (read-only): six fields and no landing part; its roles are norm-operator and
  norm-builder, with no verifier. There the skill runs as "the role the reviewer asks" (MEDIUM 1).

## The measure, re-run

On an APFS copy: f8094ba's tree, the builder's diff applied, the skill copied in; each file `cmp`-equal to the
builder's worktree.
- **coverage.py**, on the role file and `/review` at ed059eae0 and the copy's skill: rc 0 (53 LEARNT lines, 7
  bullets, 60 mapped, 3 architect lines, 63 R-ids). It fails two ways:
  - the "70" mapping removed: rc 1, `unmapped: ['70']`, R45 unmapped;
  - R40's line removed from the skill: rc 1, `mapped but absent: [40]`.
- **mutations.sh**, with TREE set to my copy: all eight RED, each on the test the plan names. m1 and m8 fail on the
  checks' own wrong cases (`**NO SUCH LESSON**`; `['3']`).
- **The suite** on the copy: 251 passed, rc 0.
- **The mapping's words**, sampled. The coverage counts ids, not words, so six rules were read beside the first
  project's lines: R10 (68), R26 (88), R33 (79, 80), R45 (70), R58 (50) and R59 (67, its second line). Each is the
  line's general form. girsa-verifier read all 63.
- **Swept:** no first-project particular (its books, Apply, the soak, its scripts) and no first-project number in the
  skill. Its description is 584 characters.

## Don't reinvent the wheel

Nothing found.
- No lesson-name parser exists: `LESSONS.md` is named in tests/test_guard.py, test_own_project.py and test_config.py
  and in two modules, and none of them reads its names.
- `landing_only` has no twin.
- The drift check `misnamed` already covers the new skill (m6).

## MEDIUM 1 - the land.py line takes whole rules away from a project without land.py

The skill's line 15: "R2, R11, R12, R22, R23, R29, R35, R42, R50, R57 and R58 hold where the project lands through
`land.py`; the rest hold in any project." Whoever checks in a guard-only project reads that line. In the normalizer,
the case #346's AFTER A names, that reader drops:
- **R2, the build's check:** the copy pinned to the commit, the builder's measure re-run, the case run and not only
  read, checks in proportion, one round. 8 of its 9 sentences name no `land.py`, gate or landing. (A script over the
  copy's skill, splitting each rule at `.` and `;`.)
- **R35, mutations:** 4 of its 5 sentences (a mutation run alone; its red read by its failing test; a green re-run).
- **R11, R22, R23, R29 and R42:** one sentence each that holds anywhere. R12 names `land.py` only as one of three
  examples.
- **R58**, which names neither `land.py` nor a gate. Its first-project line (50) named `known-good`, and the general
  form dropped it.

The test cannot see an over-listed rule. `landing_only` fails a rule that names `land.py` or a gate and is off the
line, and a listed id that is no rule. It does not fail a listed rule that names neither.

If never fixed: the first verifier of a guard-only project skips the build's check and the mutation rules, the core of
the general half #346 A gave it.

This narrows the architect's condition 3, which listed the same whole rules (those naming `land.py`, the gate or a
landing). Its aim, "A project without `land.py` keeps the other 53", is kept and widened.

The fix:
- The line scoped to the parts. For example: "Where the project does not land through `land.py`, the parts of R2,
  R11, R12, R22, R23, R29, R35, R42, R50 and R57 that name it or its gate are skipped (a gate there is the project's
  own test run), and the rest of each rule holds."
- R58 taken off the line.
- The test also fails a listed rule that names neither, with its own wrong case, as m8 has.

## LOW 1 - R26's private tmux form is refused for agents.sh

R26: "tmux runs real on a private server (`env -u TMUX TMUX_TMPDIR=<a short folder>`; ...)". The guard refuses that
form for a script whose sourced files hold `wezterm cli kill-pane`, which agents.sh's term.sh does. Run in this session
through the live guard, `env -u TMUX TMUX_TMPDIR=<scratch>/tmux ... bash <a copy>/agents.sh no-such-role` was
refused: "`wezterm cli kill-pane` here would reach WezTerm's LIVE panes". README (The terminal) gives the form that
passes, `env -u TMUX TMUX_TMPDIR=<folder> WEZTERM_UNIX_SOCKET=<socket> bash agents.sh`. It was let through earlier in
this session (V25).

If never fixed: a verifier following R26 is refused at its first case run of the session scripts.

Fix: R26 names `WEZTERM_UNIX_SOCKET=<a socket of its own>` beside `TMUX_TMPDIR`. The first project's (88) has the same
words. Whether that project's pin refuses them was not checked; it is girsa-verifier's.

## NOTE 1 - five untracked files in the builder's worktree

`blocks.out`, `claude-max-usage.csv`, `claude-usage-consolidated.csv`, `daily.out` and `monthly.out` (`git status
--short`). They are not the plan's files and not ignored, and they were not read. This repository is public. The
build's commit names its files (`land.py commit`), so they stay out of it.

## NIT 1 - test_sessions counts the --skill arguments from the folder

`pi_line[0].count("--skill") == len(os.listdir(os.path.join(PKG, "skills"))) + 1` counts every entry of
`mishmeret/skills/`, a `.DS_Store` or `__pycache__` too. The count should come from the test's own tuple of five names,
or `len(link_skills.NEEDS)`.

## NIT 2 - "Lessons 60" passes the lesson check

`re.findall(r"\b[Ll]esson \d+", "Lessons 60 and lesson 7")` gives `['lesson 7']`, so a plural with a number passes.
The pattern should be `[Ll]essons? \d+`.

## The design questions, folded in

My own read was written at 13:06:09 (`date`), before the architect's answer and girsa-verifier's read were opened.
The plan's own summary of the architect's answer was read with the plan.
- **(1) NEEDS `()` and the runner:** I agree with the architect's conditions 1-2. The normalizer has no landing part
  and no verifier, so "the role the reviewer asks" is its runner. MEDIUM 1 is on condition 3's granularity.
- **(2) The server section, opened by the change:** I agree with condition 4. board_server.py is a threaded server in
  every project with a Board.
- **girsa-verifier's read:** every change it asked for is in the skill at 10efc77d1a38. I read R2, R3, R5, R13, R26,
  R33, R42, R62, R63 and the stale 93. The plan did not take its placement of R23's first sentence, and I agree: that
  sentence binds wherever a measure runs against a server.

## Not run, not read

- A session reading the skill (the plan's own "not measured"). Not measured either: whether another role's session
  invokes the skill on its own from its description.
- The first project's table and role-file change: girsa-verifier's, after the landing.
- The mapping's words were sampled at 6 of 63; girsa-verifier read all of them.

## For the build's check

At its final commit:
- the suite;
- coverage.py and mutations.sh, re-run;
- MEDIUM 1's new wrong case, red with its check taken out;
- the case: the build's link_skills.py on a copy of the normalizer's tree (push-and-pin and review linked) and on
  Mishmeret's (all five).

# The build's check, once, at its final commit

mishmeret-verifier, 2026-12-03 13:21. On Board message #34.
- **What was checked:** the build a0c2311 and 1d43608, the code's last commit on `builder-review-procedure`. The tip
  104d4f4 changes only the builder's state and log (`git diff --stat 1d43608 104d4f4`).
- **Main** 8d2c6c6 changed no code since the branch's base eeef706 (`git diff --stat` over mishmeret/, tests/,
  README.md, LESSONS.md and .claude is empty). `git merge-tree --write-tree main 104d4f4`: rc 0.
- `role_guard.py` is not in the build, so rule 45 does not apply.

**Verdict: VERIFIED, LANDED-READY.** No findings.

## The plan review's findings, in the build

Each is in, read in the diff from the reviewed prototype (skill sha1 10efc77d1a38) to 1d43608:
- **MEDIUM 1:** the skill's line now reads "Where the project does not land through `land.py`, the parts of R2, R11,
  R12, R22, R23, R29, R35, R42, R50 and R57 that name it or its gate are skipped (a gate there is the project's own
  test run), and the rest of each rule holds". R58 is off it. `landing_only` returns `names - listed` and
  `listed - names`, and has a new wrong case, a listed rule naming neither (`['2']`). README and `NEEDS`' comment say
  the parts.
- **LOW 1:** R26 reads `env -u TMUX TMUX_TMPDIR=<a short folder> WEZTERM_UNIX_SOCKET=<a socket of its own>`.
- **NOTE 1:** none of the five untracked files is in any commit of the branch (`git diff --stat eeef706 1d43608`).
- **NIT 1:** the `--skill` count is `shipped.count("--skill") + 1`.
- **NIT 2:** the pattern is `[Ll]essons? \d+`, with "Lessons 60" among the wrong cases.

## Run

On APFS copies (`git archive`) of 1d43608, of 104d4f4, and of the tree main plus 104d4f4 would make:
- **The suite**, as the builder's brief runs it:
  - at 1d43608, rc=1, 250 passed and 1 failed: `assert 6011 <= 6000`, the builder's own state, as its message says.
    The test is test_own_project.py's
    `test_each_of_the_projects_roles_starts_on_its_own_brief_state_and_log`.
  - at 104d4f4 (that state 5,706 bytes), rc=0, 251 passed.
  - On the merged tree, test_own_project.py, test_shipped_skills.py and test_config.py: 63 passed.
- **coverage.py** on the first project's role file and `/review` at ed059eae0 and the build's skill: rc 0, 63 R-ids.
  The script is unchanged since f8094ba.
- **mutations.sh**, with TREE set to my copy of 1d43608: all eleven RED, each on the test the build names. m9 fails
  `['58']`, m10 `assert [] == ['2']`, m11 `['Lessons 60']`.
- **My own mutation:** v1 took the plural out of the lesson check's pattern. RED on the lessons test, `AssertionError:
  Lessons 60`, its own wrong case. m11 mutates the skill's text and v1 the check.
- **Frontmatter:** each of the five shipped skills' frontmatter loads as YAML (`yaml.safe_load`). The review skill's
  description is 584 characters.

## The case, run

- **Mishmeret.** On a copy of 104d4f4 holding the main clone's four links (pin 9e28def), the root `agents.sh
  no-such-role` was run through its shim with `MISHMERET_TREE` set to the copy, by R26's new form (`env -u TMUX
  TMUX_TMPDIR=<scratch> WEZTERM_UNIX_SOCKET=<scratch socket>`, scratch state and Board). The live guard let it
  through; it exited 2 at the role check.
  - The five `mishmeret-*` links point into the build's `mishmeret/skills/`, review among them.
  - guard-measure and status-report are left as they were, and no temporary link is left.
- **The normalizer.** Its config, copied (six fields, no part), and the build's `link_skills.py` into a scratch folder:
  rc 0, push-and-pin and review linked. `--pi` gives the two `--skill` arguments, as its pi builder takes them.

## Not run

- A session reading the skill. Linked skills of the same form are listed in this session (mishmeret-landing,
  mishmeret-status-report, ...), so the form loads. The review skill itself was not opened by a session.
- The normalizer's own start line through its shim: its tree has no `.claude/link_skills.py` yet. Its setup re-run
  and pin move are its operator's.
- The first project's table and role-file change: girsa-verifier's, after its pin passes this.
