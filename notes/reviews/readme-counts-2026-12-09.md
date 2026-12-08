# Review: the README's counts test (`operator-readme-counts` 869d5e5), 2026-12-09

mishmeret-operator's message #139: 869d5e5, one commit on main a511b0f, the reviewer's item 6 of "you do all 7"
(2026-12-09). It adds tests/test_readme_counts.py (+43) and changes README.md (+2 -2). Checked at 869d5e5
(`git rev-parse` in each copy) on a `git archive` copy (rc/tree) and on a scratch clone (rc/clone). Board:
http://127.0.0.1:8451/

## The check

- THE CASE, counted apart from the test. LESSONS.md has 53 lessons; all 53 of its `- ` lines are `- **[A-Z]` titles.
  mishmeret/skills/ ships 5 folders, each with a SKILL.md. The review skill has 63 rules, `- (R1)` to `- (R63)`. The
  README says "53 named rules" (:171), "**Five shipped skills**" (:173) and "(63 numbered rules" (:173-174, across a
  line wrap). Each count matches.
- THE GATE. On the archive copy: 347 passed and 1 failed, test_visitor.py's demo. Its own error is "git -C <tree>
  rev-parse HEAD gave rc 128: not a git repository", so the failure belongs to the copy. On the clone at 869d5e5: 348
  passed (344 on main, plus the 4 new).
- MUTATIONS (mutate.py, each on its own copy, the file's tests run alone):
  - m1, the lessons check out: its case [named rules] goes RED.
  - m2, the skills check out: [shipped skills] goes RED.
  - m3, the rules count out: [numbered] goes RED.
  - m5, the line-wrap allowance out: test_readme_counts_match_the_files goes RED, on the README's own wrap at
    :173-174.
  - m4, the "R1..RN in order" assert out: every test PASSES (NOTE 1).
- R5: no test in tests/ counts the README. test_guard.py, test_own_project.py and test_visitor.py name README.md for
  other things.

## Findings

- **LOW 1, a count the test does not see.** docs/REFERENCE.md:401, from a511b0f's split: "`mishmeret/skills/` holds
  five Claude Code skills". A grep of README.md, docs/REFERENCE.md and TUTORIAL.md for a count of skills, lessons or
  rules finds three lines, README.md:171 and :173 and REFERENCE.md:401; the test reads README.md alone. Seen if never
  fixed: a sixth skill ships, the README's count is caught, and REFERENCE.md keeps "five" with the test green. The fix:
  check() asks the same of docs/REFERENCE.md's skills sentence, with its stale case.
- **LOW 2, the new date does not match the tags.** README.md:208: "22 release candidates from July to December 2026".
  Girsa's tags (`git for-each-ref --sort=creatordate 'refs/tags/alpha-rc*'`) run from alpha-rc1, 2026-09-23 23:36:32,
  to alpha-rc22, 2026-12-08 11:15:32. That is 22 numbered, besides alpha-rc16-macos and alpha-rc16-pre. July is
  Girsa's first commit (2026-07-27 19:38:48). Seen if never fixed: the public README dates the release candidates two
  months early. The fix: "since July 2026", as it read before, for the work, and "September to December" for the
  candidates.
- **NOTE 1, the order assert.** m4 is green: no case shows it red. It also goes against the skill it reads:
  SKILL.md:7 says "Each rule keeps its id (R1, R2 ...), never reused". A retired rule leaves a gap, and the assert then
  fails while the README is right. Seen if never fixed: the first retired rule turns the gate red until this test
  changes. Ask that the ids are unique and increasing, with a case, or drop the assert.
- **NIT 1.** README.md:209 is 127 characters, a seventh line over 120 (main has six).

**Verdict: VERIFIED.** The test does what it says for the three counts it reads, and the gate is green. It is
LANDED-READY once LOW 1 and LOW 2 are answered; that round comes back here once.

R54: code +43 (the test), README +2 -2. Searched: tests/ for a README count test (none), and the three docs for
counts of skills, lessons and rules (three lines, LOW 1).

Not read: the rest of a511b0f's docs/REFERENCE.md and TUTORIAL.md beyond the skills section and the count grep. The
operator says the facts in them are its reading of config.py and board.py, checked by no one else.

## The round on V101 (a9ddd6d, message #145; its once-back)

`git diff 869d5e5 a9ddd6d`: README.md (+4 -4) and the test (+29 -21), nothing else.
- LOW 1, taken. check(readme, reference) also asks docs/REFERENCE.md for "holds <n> Claude Code skills", with its own
  stale case.
- LOW 2, taken. "140,000+ lines of code and tests since July 2026, and 22 release candidates from September to
  December 2026" matches the tags (alpha-rc1 2026-09-23, alpha-rc22 2026-12-08).
- NOTE 1, taken. The order assert is gone, and rules are counted by their definition lines.
- NIT 1, taken. The paragraph's lines measure 116, 112, 117, 111 and 48.
- The suite on a scratch clone at a9ddd6d gave 349 passed.
- Mutations (mutate2.py, each on its own copy): each of the four count asserts taken out turns its own stale case RED
  and only it. The wrap allowance taken out turns the main test RED.
- The watch faults' branch (40ace4f) changes README.md, docs/REFERENCE.md and two skills, but no counted line, rule
  definition or lesson title (a grep of `git diff a9ddd6d...40ace4f` found none). So the order in which the two land
  changes no count, and the landing's gate runs on the rebased tree.

No finding. **Verdict on the round: VERIFIED, LANDED-READY.**
