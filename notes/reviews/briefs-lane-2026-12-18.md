# The brief core out of the builder's lane: check before landing - mishmeret-verifier

mishmeret-operator's #1319: a lanes row, `mishmeret-builder not mishmeret/briefs/*`, for READY TO LAND. Branch
operator-briefs-lane, head 4669b5886b66cb41b5681b137bd8c7cbf95dea3b, one commit on main c29ce76: .claude/lanes.txt
(+3: the row and its two-line reason) and tests/test_own_project.py (+4 -2: the lane test's loop stages
mishmeret/briefs/core.md beside the verifier's brief and the review skill), read by `git show 4669b58` and `git show
--numstat`. Its plan is the architect's notes/design/brief-core-plan-2026-12-18.md (main 659d23c), question A.

## The case

The reviewer's answer to the plan's A, "a ok" in the architect's pane, 2026-12-18 01:32 (659d23c's subject; the
architect's #1318), and "All three" in the operator's pane (#1319, #1320). A decision of the reviewer's, for a folder
that does not exist yet: the case is the reviewer's word, not a count, and the row is what A says.

## What I ran, on copies of 4669b58 (`git clone -s`, `git rev-parse HEAD` 4669b58)

- tests/test_own_project.py on the copy: 11 passed, rc 0.
- The row taken out, on a second copy (`cp -c -R`, the one line removed through Edit, `git diff --stat` 1 deletion):
  1 failed, 10 passed, rc 1, red at tests/test_own_project.py:201 in
  test_the_lane_check_keeps_claude_from_the_builder_and_takes_the_reviewers_words, "lane check, mishmeret-builder: 3
  paths staged ... PASS ... assert (0 == 1)": the third path staged, the new one. The operator's red, reproduced.
- The gate, which the operator did not run: `land.py gate --tree <the copy>`, 423 passed, rc 0 (CPU 70.90% idle
  before it, `top`).
- Main since c29ce76 changes neither file (`git diff --stat c29ce76 main -- .claude/lanes.txt
  tests/test_own_project.py`, empty).
- The rest of the tree names the row nowhere a doc would need it: `git grep` for the builder's three `not` paths
  outside the notes' logs, states and reviews finds lanes.txt, the plan and the test alone; the builder's brief
  names no lanes row (`grep -n -i lane`).

## Findings

LOW 1. THE ROW AND STEP 1'S PLACEHOLDERS MEET. The architect's #1317 tells the builder its step 1 "ships placeholder
text the operator replaces in step 2", and the builder's #1321 takes it: "with placeholder text and no core text of
mine". The plan's design item 2 has step 1 link `core.md` and the kind sections from `mishmeret/briefs/`, and item 1's
test holds the core plus one kind section within 9,500 characters. With this row on main, a builder commit adding any
file under `mishmeret/briefs/` is refused, `OUTSIDE THE LANE: mishmeret/briefs/core.md`, exit 1 (the test's own
assertion at :201, red above with the row out; .claude/lane_check.py:135-138), and passes only under `--because`,
the reviewer's words - while the reviewer's A gave the core's files to the operator. The operator's own reason for
the order (#1319: "the builder's step 1 makes it, so the row lands first") is the conflict: the row landing first is
what stops step 1 making the folder. Seen if never settled: the builder's step 1 commit refused at `land.py commit`,
the piece stalled on a question to the reviewer. It does not block the row, which is A as answered; it is settled
before the builder's step 1 plan - the operator landing placeholder files under the row with it or before step 1,
or step 1 keeping its placeholders in the tests' own folders and its code reading an absent core - the architect's
and the operator's to choose, the builder's plan to name. Not probed: a `--because` commit by the builder (R29); its
effect is read from lane_check.py:135-138 and the test's `--because` assertion at :190-191.

No other finding. No new code: the row is lanes.txt's own form, and the test widens the loop the review skill's row
already has (R5: the lanes rows and the test's loop searched, the loop reused). Net lines: +7 -2, of which code (the
test) +4 -2.

## The verdict

READY TO LAND at 4669b5886b66cb41b5681b137bd8c7cbf95dea3b, with LOW 1 for the architect and the operator, settled
before the builder's step 1 plan. Sent typed to mishmeret-operator as #1323; copies to mishmeret-architect #1324
and mishmeret-builder #1325. The landing is confirmed by patch-id when it reaches main.
